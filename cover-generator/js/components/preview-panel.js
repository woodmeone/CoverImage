import ImageApi from '../api/image-api.js';
import Storage from '../utils/storage.js';

const RATIO_TO_SIZE = {
    '4:3': '1024x768',
    '3:4': '768x1024',
    '1:1': '1024x1024',
    '16:9': '1024x576'
};

function normalizeBaseUrl(url) {
    if (!url) return '';
    let normalized = url.trim().replace(/\/+$/, '');
    if (!normalized.startsWith('http://') && !normalized.startsWith('https://')) {
        normalized = 'https://' + normalized;
    }
    return normalized;
}

function buildImageEndpoint(baseUrl) {
    const normalized = normalizeBaseUrl(baseUrl);
    if (!normalized) throw new Error('Base URL 不能为空');
    if (/\/v1\/images\/generations$/i.test(normalized)) return normalized;
    if (/\/v1\/images$/i.test(normalized)) return `${normalized}/generations`;
    if (/\/v1\/chat\/completions$/i.test(normalized)) {
        return normalized.replace('/v1/chat/completions', '/v1/images/generations');
    }
    if (/\/v1$/i.test(normalized)) return `${normalized}/images/generations`;
    return `${normalized}/v1/images/generations`;
}

function isHttpUrl(str) {
    return typeof str === 'string' && (str.startsWith('http://') || str.startsWith('https://'));
}

function pickImageUrlCandidate(value) {
    if (!value || typeof value !== 'object') return '';
    const candidates = [
        value.image_url?.url,
        value.output_url,
        value.download_url,
        value.file_url,
        value.signed_url,
        value.uri,
        value.url
    ].filter(isHttpUrl);
    return candidates[0] || '';
}

function extractImageUrl(data) {
    const candidates = [];

    function walk(value) {
        if (!value) return;
        if (Array.isArray(value)) {
            value.forEach(walk);
            return;
        }
        if (typeof value !== 'object') return;

        const sourceUrl = pickImageUrlCandidate(value);
        if (sourceUrl) candidates.push(sourceUrl);

        if (value.image_url?.url && isHttpUrl(value.image_url.url)) {
            candidates.push(value.image_url.url);
        }
        if (isHttpUrl(value.url)) {
            candidates.push(value.url);
        }

        Object.values(value).forEach(walk);
    }

    walk(data);

    for (const url of candidates) {
        if (isHttpUrl(url)) return url;
    }
    return '';
}

function extractBase64Image(data) {
    function walk(value) {
        if (!value) return null;
        if (Array.isArray(value)) {
            for (const item of value) {
                const result = walk(item);
                if (result) return result;
            }
            return null;
        }
        if (typeof value !== 'object') return null;

        const inlineData = value.inlineData || value.inline_data;
        if (inlineData && inlineData.data) {
            const mimeType = inlineData.mimeType || inlineData.mime_type || 'image/png';
            return { base64: inlineData.data, mimeType };
        }

        if (value.b64_json) {
            const mimeType = value.mimeType || 'image/png';
            return { base64: value.b64_json, mimeType };
        }

        for (const v of Object.values(value)) {
            const result = walk(v);
            if (result) return result;
        }
        return null;
    }
    return walk(data);
}

async function generateImageDirect(prompt, ratio, config) {
    const { base_url, api_key, model } = config;
    const endpoint = buildImageEndpoint(base_url);
    const size = RATIO_TO_SIZE[ratio] || '1024x1024';
    const actualModel = model || 'dall-e-3';

    const payload = {
        prompt,
        model: actualModel,
        n: 1,
        size,
        quality: 'medium'
    };

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 180000);

    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${api_key}`,
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify(payload),
            signal: controller.signal
        });

        const rawText = await response.text();
        let data;
        try {
            data = rawText ? JSON.parse(rawText) : {};
        } catch {
            throw new Error(`接口返回非 JSON: ${rawText.slice(0, 300)}`);
        }

        if (!response.ok) {
            const detail = data.error?.message || data.error?.code || data.message || data.msg || '';
            const lines = [`HTTP ${response.status}`];
            if (detail) lines.push(`详情: ${detail}`);
            if (response.status === 401 || response.status === 403) {
                lines.push('提示: 401/403 通常表示 API Key 无效或无权限');
            } else if (response.status === 429) {
                lines.push('提示: 429 表示请求过于频繁或额度不足');
            } else if (response.status >= 500) {
                lines.push('提示: 5xx 是上游服务异常');
            }
            throw new Error(lines.join('\n'));
        }

        const imageUrl = extractImageUrl(data);
        if (imageUrl) {
            const revisedPrompt = (data.data || [])[0]?.revised_prompt || null;
            return { image_url: imageUrl, revised_prompt: revisedPrompt };
        }

        const base64Image = extractBase64Image(data);
        if (base64Image) {
            const dataUrl = `data:${base64Image.mimeType};base64,${base64Image.base64}`;
            return { image_url: dataUrl, revised_prompt: null };
        }

        console.error('无法解析响应:', JSON.stringify(data, null, 2).slice(0, 1000));
        throw new Error('未从响应中解析到图片 URL 或 base64 数据');
    } catch (err) {
        if (err.name === 'AbortError') {
            throw new Error('请求超时（180秒）');
        }
        throw err;
    } finally {
        clearTimeout(timeoutId);
    }
}

class PreviewPanel {
    constructor(state) {
        this.state = state;
        this._api = new ImageApi();
        this._storage = new Storage();
        this._onStageChange = this._onStageChange.bind(this);
        this._onResultChange = this._onResultChange.bind(this);
        this._onErrorChange = this._onErrorChange.bind(this);
        this._onOpenNewTab = this._onOpenNewTab.bind(this);
        this._onDownload = this._onDownload.bind(this);
        this._onRegenerate = this._onRegenerate.bind(this);
        this._onSatisfied = this._onSatisfied.bind(this);
        this._onRetry = this._onRetry.bind(this);
        this._profileUpdated = false;
    }

    init() {
        this._cacheDOM();
        this._bindEvents();
        this._subscribeState();
    }

    _cacheDOM() {
        this._placeholder = document.getElementById('preview-placeholder');
        this._content = document.getElementById('preview-content');
        this._image = document.getElementById('preview-image');
        this._openNewTabBtn = document.getElementById('open-new-tab-btn');
        this._downloadBtn = document.getElementById('download-btn');
        this._regenerateBtn = document.getElementById('regenerate-btn');
        this._satisfiedBtn = document.getElementById('satisfied-btn');
        this._loadingEl = document.getElementById('preview-loading');
        this._errorEl = document.getElementById('preview-error');
        this._retryBtn = document.getElementById('preview-retry-btn');
    }

    _bindEvents() {
        if (this._openNewTabBtn) {
            this._openNewTabBtn.addEventListener('click', this._onOpenNewTab);
        }
        if (this._downloadBtn) {
            this._downloadBtn.addEventListener('click', this._onDownload);
        }
        if (this._regenerateBtn) {
            this._regenerateBtn.addEventListener('click', this._onRegenerate);
        }
        if (this._satisfiedBtn) {
            this._satisfiedBtn.addEventListener('click', this._onSatisfied);
        }
        if (this._retryBtn) {
            this._retryBtn.addEventListener('click', this._onRetry);
        }
    }

    _subscribeState() {
        this.state.subscribe('stage', this._onStageChange);
        this.state.subscribe('result', this._onResultChange);
        this.state.subscribe('error', this._onErrorChange);
    }

    _onStageChange(stage) {
        switch (stage) {
            case 'generating':
                this._profileUpdated = false;
                this._showLoading();
                this._generate();
                break;
            case 'preview':
                this._showPreview();
                break;
            default:
                if (stage !== 'generating') {
                    this._hideLoading();
                }
                break;
        }
    }

    _onResultChange(result) {
        if (result && this.state.getState().stage === 'preview') {
            this._showPreview();
        }
    }

    _onErrorChange(error) {
        if (error && this.state.getState().stage === 'form_edit') {
            this._showError(error);
        }
    }

    async _generate() {
        const { form, ratio } = this.state.getState();

        if (!form || !ratio) {
            this.state.setState({
                stage: 'form_edit',
                error: '缺少必要参数，请检查表单'
            });
            return;
        }

        try {
            const promptPayload = { ...form, ratio };
            const promptData = await this._api.fetchGeneratePrompt(promptPayload);

            const imageApiConfig = {};
            const fullConfig = this._storage.get('cover_generator_full_config');
            if (fullConfig?.image) {
                imageApiConfig.base_url = fullConfig.image.baseUrl || '';
                imageApiConfig.api_key = fullConfig.image.apiKey || '';
                imageApiConfig.model = fullConfig.image.model || 'dall-e-3';
            }

            if (!imageApiConfig.base_url || !imageApiConfig.api_key) {
                throw new Error('请先配置生图 API（点击右上角「API配置」按钮）');
            }

            const prompt = promptData.full_prompt || promptData.prompt || '';
            const imageResult = await generateImageDirect(prompt, ratio, imageApiConfig);

            const result = {
                image_url: imageResult.image_url,
                prompt: prompt,
                simple_prompt: promptData.simple_prompt || '',
                design_notes: promptData.design_notes || '',
                timestamp: Date.now()
            };

            this.state.setState({
                result,
                stage: 'preview',
                error: null
            });

            this._storage.addHistoryItem({
                imageUrl: result.image_url,
                prompt: result.prompt,
                ratio,
                timestamp: result.timestamp
            });
        } catch (err) {
            this.state.setState({
                stage: 'form_edit',
                error: err.message || '生成失败，请重试'
            });
        }
    }

    _showLoading() {
        if (this._placeholder) this._placeholder.classList.add('hidden');
        if (this._content) this._content.classList.add('hidden');
        if (this._errorEl) this._errorEl.classList.add('hidden');
        if (this._loadingEl) this._loadingEl.classList.remove('hidden');
    }

    _hideLoading() {
        if (this._loadingEl) this._loadingEl.classList.add('hidden');
    }

    _showPreview() {
        const { result } = this.state.getState();
        if (!result) return;

        this._hideLoading();

        if (this._placeholder) this._placeholder.classList.add('hidden');
        if (this._errorEl) this._errorEl.classList.add('hidden');

        if (this._image) {
            this._image.src = result.image_url;
        }
        if (this._content) {
            this._content.classList.remove('hidden');
        }

        if (this._satisfiedBtn) {
            this._satisfiedBtn.classList.toggle('hidden', this._profileUpdated);
        }
    }

    _showError(message) {
        this._hideLoading();
        if (this._placeholder) this._placeholder.classList.add('hidden');
        if (this._content) this._content.classList.add('hidden');

        if (this._errorEl) {
            this._errorEl.innerHTML = '';
            const msgSpan = document.createElement('span');
            msgSpan.textContent = message;
            this._errorEl.appendChild(msgSpan);

            if (this._retryBtn) {
                this._errorEl.appendChild(this._retryBtn);
                this._retryBtn.classList.remove('hidden');
            }
            this._errorEl.classList.remove('hidden');
        }
    }

    _onOpenNewTab() {
        const { result } = this.state.getState();
        if (result?.image_url) {
            window.open(result.image_url, '_blank');
        }
    }

    async _onDownload() {
        const { result } = this.state.getState();
        if (!result?.image_url) return;

        this._downloadBtn.disabled = true;
        const originalText = this._downloadBtn.textContent;
        this._downloadBtn.innerHTML = '<span class="loading-spinner loading-spinner-sm"></span>下载中...';

        try {
            const response = await fetch(result.image_url);
            if (!response.ok) throw new Error('下载失败');

            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `cover_${result.timestamp || Date.now()}.png`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        } catch {
            const a = document.createElement('a');
            a.href = result.image_url;
            a.download = `cover_${result.timestamp || Date.now()}.png`;
            a.target = '_blank';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        } finally {
            this._downloadBtn.disabled = false;
            this._downloadBtn.textContent = originalText;
        }

        this._updateProfile();
    }

    _onRegenerate() {
        this.state.setState({
            stage: 'form_edit',
            result: null,
            error: null
        });
    }

    _onRetry() {
        this.state.setState({
            stage: 'generating',
            error: null
        });
    }

    async _onSatisfied() {
        if (this._profileUpdated) return;

        await this._updateProfile();

        if (this._satisfiedBtn) {
            this._satisfiedBtn.disabled = true;
            this._satisfiedBtn.textContent = '已反馈';
        }
    }

    async _updateProfile() {
        if (this._profileUpdated) return;

        const { form, analysis, result } = this.state.getState();
        if (!form) return;

        this._profileUpdated = true;

        try {
            const parsed = analysis?.parsed || {};

            await this._api.fetchUpdateProfile({
                template: form.template || '',
                color_scheme: form.color_scheme || '',
                content_type: parsed.content_type || '',
                emotion: parsed.emotion || '',
                theme: parsed.theme || '',
                primary_copy: form.primary_copy || '',
                satisfied: true
            });

            this._storage.updateUserProfile({
                templates: {
                    [form.template]: 1
                },
                colorSchemes: {
                    [form.color_scheme]: 1
                },
                contentTypes: {
                    [parsed.content_type || 'unknown']: 1
                }
            });
        } catch {}
    }

    destroy() {
        if (this._openNewTabBtn) {
            this._openNewTabBtn.removeEventListener('click', this._onOpenNewTab);
        }
        if (this._downloadBtn) {
            this._downloadBtn.removeEventListener('click', this._onDownload);
        }
        if (this._regenerateBtn) {
            this._regenerateBtn.removeEventListener('click', this._onRegenerate);
        }
        if (this._satisfiedBtn) {
            this._satisfiedBtn.removeEventListener('click', this._onSatisfied);
        }
        if (this._retryBtn) {
            this._retryBtn.removeEventListener('click', this._onRetry);
        }
        this.state.unsubscribe('stage', this._onStageChange);
        this.state.unsubscribe('result', this._onResultChange);
        this.state.unsubscribe('error', this._onErrorChange);
    }
}

export { PreviewPanel };

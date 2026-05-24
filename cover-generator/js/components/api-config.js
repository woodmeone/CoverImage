import Storage from '../utils/storage.js';

class ApiConfig {
    constructor(state) {
        this.state = state;
        this._storage = new Storage();
        this._onOpenModal = this._onOpenModal.bind(this);
        this._onCloseModal = this._onCloseModal.bind(this);
        this._onSave = this._onSave.bind(this);
        this._onOverlayClick = this._onOverlayClick.bind(this);
        this._onKeyDown = this._onKeyDown.bind(this);
    }

    init() {
        this._cacheDOM();
        this._bindEvents();
        this._loadSavedConfig();
    }

    _cacheDOM() {
        this._triggerBtn = document.getElementById('api-config-btn');
        this._modal = document.getElementById('api-config-modal');
        this._closeBtn = document.getElementById('api-config-close');
        this._saveBtn = document.getElementById('api-config-save');
        this._cancelBtn = document.getElementById('api-config-cancel');
        this._statusEl = document.getElementById('api-config-status');
        
        this._llmBaseUrl = document.getElementById('llm-base-url');
        this._llmApiKey = document.getElementById('llm-api-key');
        this._llmModel = document.getElementById('llm-model');
        
        this._imageBaseUrl = document.getElementById('image-base-url');
        this._imageApiKey = document.getElementById('image-api-key');
        this._imageModel = document.getElementById('image-model');
    }

    _bindEvents() {
        if (this._triggerBtn) {
            this._triggerBtn.addEventListener('click', this._onOpenModal);
        }
        if (this._closeBtn) {
            this._closeBtn.addEventListener('click', this._onCloseModal);
        }
        if (this._saveBtn) {
            this._saveBtn.addEventListener('click', this._onSave);
        }
        if (this._cancelBtn) {
            this._cancelBtn.addEventListener('click', this._onCloseModal);
        }
        if (this._modal) {
            this._modal.addEventListener('click', this._onOverlayClick);
        }
    }

    _loadSavedConfig() {
        const config = this._storage.get('cover_generator_full_config');
        if (!config) return;

        if (config.llm) {
            if (this._llmBaseUrl) this._llmBaseUrl.value = config.llm.baseUrl || '';
            if (this._llmApiKey) this._llmApiKey.value = config.llm.apiKey || '';
            if (this._llmModel) this._llmModel.value = config.llm.model || '';
        }
        if (config.image) {
            if (this._imageBaseUrl) this._imageBaseUrl.value = config.image.baseUrl || '';
            if (this._imageApiKey) this._imageApiKey.value = config.image.apiKey || '';
            if (this._imageModel) this._imageModel.value = config.image.model || '';
        }
    }

    _onOpenModal() {
        if (!this._modal) return;
        this._loadSavedConfig();
        this._clearStatus();
        this._modal.classList.remove('hidden');
        document.addEventListener('keydown', this._onKeyDown);
        if (this._llmApiKey) this._llmApiKey.focus();
    }

    _onCloseModal() {
        if (!this._modal) return;
        this._modal.classList.add('hidden');
        document.removeEventListener('keydown', this._onKeyDown);
    }

    _onOverlayClick(e) {
        if (e.target === this._modal) {
            this._onCloseModal();
        }
    }

    _onKeyDown(e) {
        if (e.key === 'Escape') {
            this._onCloseModal();
        }
    }

    async _onSave() {
        const llmConfig = {
            baseUrl: this._llmBaseUrl ? this._llmBaseUrl.value.trim() : '',
            apiKey: this._llmApiKey ? this._llmApiKey.value.trim() : '',
            model: this._llmModel ? this._llmModel.value.trim() : 'gpt-4o-mini'
        };

        const imageConfig = {
            baseUrl: this._imageBaseUrl ? this._imageBaseUrl.value.trim() : '',
            apiKey: this._imageApiKey ? this._imageApiKey.value.trim() : '',
            model: this._imageModel ? this._imageModel.value.trim() : 'dall-e-3'
        };

        if (llmConfig.baseUrl && !this._isValidUrl(llmConfig.baseUrl)) {
            this._showStatus('LLM API 地址格式无效', 'error');
            return;
        }
        if (imageConfig.baseUrl && !this._isValidUrl(imageConfig.baseUrl)) {
            this._showStatus('生图 API 地址格式无效', 'error');
            return;
        }
        if (!llmConfig.apiKey) {
            this._showStatus('LLM API Key 为必填项', 'error');
            return;
        }
        if (!imageConfig.apiKey) {
            this._showStatus('生图 API Key 为必填项', 'error');
            return;
        }

        const fullConfig = { llm: llmConfig, image: imageConfig };
        this._storage.set('cover_generator_full_config', fullConfig);

        this._storage.saveApiConfig({
            baseUrl: imageConfig.baseUrl,
            apiKey: imageConfig.apiKey,
            model: imageConfig.model
        });

        try {
            const response = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    llm_base_url: llmConfig.baseUrl || 'https://api.openai.com/v1',
                    llm_api_key: llmConfig.apiKey,
                    llm_model: llmConfig.model || 'gpt-4o-mini'
                })
            });
            if (!response.ok) {
                throw new Error('保存配置失败');
            }
            this._showStatus('配置已保存', 'success');
        } catch (err) {
            this._showStatus('前端配置已保存，后端配置保存失败: ' + err.message, 'warning');
        }

        setTimeout(() => {
            this._onCloseModal();
        }, 800);
    }

    _isValidUrl(str) {
        try {
            const url = new URL(str);
            return url.protocol === 'http:' || url.protocol === 'https:';
        } catch {
            return false;
        }
    }

    _showStatus(message, type) {
        if (!this._statusEl) return;
        this._statusEl.textContent = message;
        this._statusEl.className = 'api-config-status';
        if (type === 'error') this._statusEl.classList.add('error');
        else if (type === 'success') this._statusEl.classList.add('success');
        else if (type === 'warning') this._statusEl.classList.add('warning');
        this._statusEl.classList.remove('hidden');
    }

    _clearStatus() {
        if (!this._statusEl) return;
        this._statusEl.textContent = '';
        this._statusEl.className = 'api-config-status hidden';
    }

    destroy() {
        if (this._triggerBtn) {
            this._triggerBtn.removeEventListener('click', this._onOpenModal);
        }
        if (this._closeBtn) {
            this._closeBtn.removeEventListener('click', this._onCloseModal);
        }
        if (this._saveBtn) {
            this._saveBtn.removeEventListener('click', this._onSave);
        }
        if (this._cancelBtn) {
            this._cancelBtn.removeEventListener('click', this._onCloseModal);
        }
        if (this._modal) {
            this._modal.removeEventListener('click', this._onOverlayClick);
        }
        document.removeEventListener('keydown', this._onKeyDown);
    }
}

export { ApiConfig };

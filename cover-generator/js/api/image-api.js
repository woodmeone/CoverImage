class ImageApi {
    constructor() {
        this._baseUrl = '';
    }

    setBaseUrl(url) {
        this._baseUrl = url.replace(/\/$/, '');
    }

    async fetchAnalyze(content, fileName, fileType, ratio) {
        const url = `${this._baseUrl}/api/analyze`;
        const body = { content, file_name: fileName, file_type: fileType, ratio };
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 120000);

        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body),
                signal: controller.signal
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => null);
                const message = errorData?.detail || `请求失败 (${response.status})`;
                throw new Error(message);
            }

            const result = await response.json();
            if (!result.success) {
                throw new Error(result.error?.message || '分析失败');
            }

            return result.data;
        } catch (err) {
            if (err.name === 'AbortError') {
                throw new Error('请求超时，请检查服务是否正常运行');
            }
            throw err;
        } finally {
            clearTimeout(timeoutId);
        }
    }

    async fetchGeneratePrompt(formData) {
        const url = `${this._baseUrl}/api/generate-prompt`;
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 120000);

        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(formData),
                signal: controller.signal
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => null);
                const message = errorData?.detail || `请求失败 (${response.status})`;
                throw new Error(message);
            }

            const result = await response.json();
            if (!result.success) {
                throw new Error(result.error?.message || 'Prompt生成失败');
            }

            return result.data;
        } catch (err) {
            if (err.name === 'AbortError') {
                throw new Error('请求超时，请检查服务是否正常运行');
            }
            throw err;
        } finally {
            clearTimeout(timeoutId);
        }
    }

    async fetchGenerateImage(prompt, ratio, apiConfig) {
        const url = `${this._baseUrl}/api/generate-image`;
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 200000);

        try {
            const body = { prompt, ratio, api_config: apiConfig };
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body),
                signal: controller.signal
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => null);
                const message = errorData?.detail || `请求失败 (${response.status})`;
                throw new Error(message);
            }

            const result = await response.json();
            if (!result.success) {
                throw new Error(result.error?.message || '图片生成失败');
            }

            return result.data;
        } catch (err) {
            if (err.name === 'AbortError') {
                throw new Error('图片生成超时，请稍后重试');
            }
            throw err;
        } finally {
            clearTimeout(timeoutId);
        }
    }

    async fetchUpdateProfile(profileData) {
        const url = `${this._baseUrl}/api/update-profile`;
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 10000);

        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(profileData),
                signal: controller.signal
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => null);
                const message = errorData?.detail || `请求失败 (${response.status})`;
                throw new Error(message);
            }

            const result = await response.json();
            return result;
        } catch (err) {
            if (err.name === 'AbortError') {
                throw new Error('请求超时');
            }
            throw err;
        } finally {
            clearTimeout(timeoutId);
        }
    }
}

export default ImageApi;

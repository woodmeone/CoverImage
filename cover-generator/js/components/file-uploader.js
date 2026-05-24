import ImageApi from '../api/image-api.js';
import Storage from '../utils/storage.js';

const ALLOWED_EXTENSIONS = ['.md', '.txt', '.ass', '.srt'];
const MAX_FILE_SIZE = 10 * 1024 * 1024;

const EXTENSION_TYPE_MAP = {
    '.md': 'script',
    '.txt': 'text',
    '.ass': 'subtitle',
    '.srt': 'subtitle'
};

const ERROR_MESSAGES = {
    format: '不支持该格式，请上传md/txt/ass/srt文件',
    size: '文件大小超过限制（最大10MB）',
    empty: '文件内容为空，请检查后重新上传',
    read_fail: '文件读取失败，请重试',
    parse_fail: '内容解析失败，请重试',
    network: '网络连接失败，请检查服务是否启动'
};

class FileUploader {
    constructor(state) {
        this.state = state;
        this._fileInfo = null;
        this._pasteContent = '';
        this._dragCounter = 0;
        this._api = new ImageApi();
        this._storage = new Storage();
    }

    init() {
        this._cacheDOM();
        this._bindEvents();
        this._subscribeState();
    }

    _cacheDOM() {
        this._section = document.getElementById('upload-section');
        this._fileInput = document.getElementById('file-input');
        this._dropzone = document.getElementById('upload-dropzone');
        this._pasteInput = document.getElementById('paste-input');
        this._parseBtn = document.getElementById('parse-btn');
        this._fileInfoEl = document.getElementById('file-info');
        this._errorEl = document.getElementById('upload-error');
        this._separator = document.getElementById('upload-separator');
    }

    _bindEvents() {
        this._dropzone.addEventListener('click', () => this._fileInput.click());

        this._dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
        });

        this._dropzone.addEventListener('dragenter', (e) => {
            e.preventDefault();
            this._dragCounter++;
            this._dropzone.classList.add('dragover');
        });

        this._dropzone.addEventListener('dragleave', () => {
            this._dragCounter--;
            if (this._dragCounter === 0) {
                this._dropzone.classList.remove('dragover');
            }
        });

        this._dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            this._dragCounter = 0;
            this._dropzone.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            if (file) this._handleFile(file);
        });

        this._fileInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) this._handleFile(file);
        });

        this._pasteInput.addEventListener('input', () => {
            this._pasteContent = this._pasteInput.value.trim();
            if (this._pasteContent) {
                this._clearFileInfo();
                this._clearError();
            }
        });

        this._parseBtn.addEventListener('click', () => this._parse());
    }

    _subscribeState() {
        this.state.subscribe('stage', (stage) => {
            if (stage === 'ratio_select') {
                this._reset();
            }
        });

        this.state.subscribe('ratio', (ratio) => {
            if (ratio) {
                this._section.classList.remove('disabled');
            } else {
                this._section.classList.add('disabled');
            }
        });
    }

    _handleFile(file) {
        this._clearError();

        const ext = this._getExtension(file.name);
        if (!ALLOWED_EXTENSIONS.includes(ext)) {
            this._showError(ERROR_MESSAGES.format);
            this._fileInput.value = '';
            return;
        }

        if (file.size > MAX_FILE_SIZE) {
            this._showError(ERROR_MESSAGES.size);
            this._fileInput.value = '';
            return;
        }

        const reader = new FileReader();
        reader.onload = (e) => {
            const content = e.target.result;
            if (!content || !content.trim()) {
                this._showError(ERROR_MESSAGES.empty);
                this._fileInput.value = '';
                return;
            }

            this._fileInfo = {
                name: file.name,
                type: EXTENSION_TYPE_MAP[ext],
                size: file.size,
                content: content
            };

            this._pasteInput.value = '';
            this._pasteContent = '';
            this._showFileInfo();
            this._clearError();
        };
        reader.onerror = () => {
            this._showError(ERROR_MESSAGES.read_fail);
            this._fileInput.value = '';
        };
        reader.readAsText(file);
    }

    async _parse() {
        this._clearError();

        let fileInfo = null;

        if (this._fileInfo) {
            fileInfo = { ...this._fileInfo };
        } else {
            this._pasteContent = this._pasteInput.value.trim();
            if (this._pasteContent) {
                fileInfo = {
                    name: 'pasted-text.txt',
                    type: 'text',
                    size: new Blob([this._pasteContent]).size,
                    content: this._pasteContent
                };
            }
        }

        if (!fileInfo) {
            this._showError(ERROR_MESSAGES.empty);
            return;
        }

        this._setLoading(true);
        this.state.setState({
            file: fileInfo,
            stage: 'parsing',
            error: null,
            loading: { ...this.state.getState().loading, analyze: true }
        });

        try {
            const analysis = await this._api.fetchAnalyze(
                fileInfo.content,
                fileInfo.name,
                fileInfo.type,
                this.state.getState().ratio
            );

            this.state.setState({
                analysis,
                stage: 'form_edit',
                error: null,
                loading: { ...this.state.getState().loading, analyze: false }
            });
        } catch (err) {
            this.state.setState({
                stage: 'file_upload',
                error: err.message,
                loading: { ...this.state.getState().loading, analyze: false }
            });
            this._showError(err.message || ERROR_MESSAGES.parse_fail);
        } finally {
            this._setLoading(false);
        }
    }

    _setLoading(loading) {
        if (loading) {
            this._parseBtn.disabled = true;
            this._parseBtn.dataset.originalText = this._parseBtn.textContent;
            this._parseBtn.innerHTML = '<span class="loading-spinner loading-spinner-sm"></span>解析中...';
        } else {
            this._parseBtn.disabled = false;
            this._parseBtn.textContent = this._parseBtn.dataset.originalText || '解析内容';
        }
    }

    _getExtension(fileName) {
        const dotIndex = fileName.lastIndexOf('.');
        if (dotIndex === -1) return '';
        return fileName.slice(dotIndex).toLowerCase();
    }

    _showFileInfo() {
        const sizeStr = this._formatSize(this._fileInfo.size);
        this._fileInfoEl.innerHTML =
            '<span class="file-name">' + this._escapeHtml(this._fileInfo.name) + '</span>' +
            '<span class="file-size">' + sizeStr + '</span>';
        this._fileInfoEl.classList.remove('hidden');
        this._dropzone.classList.add('has-file');
    }

    _clearFileInfo() {
        this._fileInfo = null;
        this._fileInfoEl.innerHTML = '';
        this._fileInfoEl.classList.add('hidden');
        this._dropzone.classList.remove('has-file');
    }

    _showError(message) {
        this._errorEl.textContent = message;
        this._errorEl.classList.remove('hidden');
        this.state.setState({ error: message });
    }

    _clearError() {
        this._errorEl.textContent = '';
        this._errorEl.classList.add('hidden');
    }

    _formatSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    _escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    _reset() {
        this._fileInfo = null;
        this._pasteContent = '';
        this._fileInput.value = '';
        this._pasteInput.value = '';
        this._clearFileInfo();
        this._clearError();
        this._setLoading(false);
    }
}

export { FileUploader };

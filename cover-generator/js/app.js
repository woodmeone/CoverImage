import { StateManager, INITIAL_STATE } from './state.js';
import { RatioSelector } from './components/ratio-selector.js';
import { FileUploader } from './components/file-uploader.js';
import { FormEditor } from './components/form-editor.js';
import { PreviewPanel } from './components/preview-panel.js';
import { ApiConfig } from './components/api-config.js';
import Storage from './utils/storage.js';

const TOAST_DURATION = 3000;

const VALID_TRANSITIONS = {
    ratio_select: ['file_upload'],
    file_upload: ['parsing', 'ratio_select'],
    parsing: ['form_edit', 'error', 'file_upload'],
    recommending: ['form_edit', 'error'],
    form_edit: ['generating', 'file_upload'],
    generating: ['preview', 'error', 'form_edit'],
    preview: ['form_edit', 'ratio_select'],
    error: ['file_upload', 'form_edit', 'generating']
};

class App {
    constructor() {
        this.state = new StateManager();
        this.components = {};
        this._storage = new Storage();
        this._toastTimer = null;
        this._onStateError = this._onStateError.bind(this);
        this._onReset = this._onReset.bind(this);
    }

    async init() {
        this._initApiConfig();

        this.components.ratioSelector = new RatioSelector(this.state);
        this.components.fileUploader = new FileUploader(this.state);
        this.components.formEditor = new FormEditor(this.state);
        this.components.previewPanel = new PreviewPanel(this.state);
        this.components.apiConfig = new ApiConfig(this.state);

        Object.values(this.components).forEach(c => c.init());

        this._bindGlobalEvents();
        this._subscribeGlobalState();

        this.state.setState({ stage: 'ratio_select' });
    }

    _initApiConfig() {
        const config = this._storage.loadApiConfig();
        if (!config) {
            this._storage.saveApiConfig({
                baseUrl: '',
                apiKey: '',
                model: ''
            });
        }
    }

    _bindGlobalEvents() {
        const resetBtn = document.getElementById('reset-btn');
        if (resetBtn) {
            resetBtn.addEventListener('click', this._onReset);
        }

        window.addEventListener('unhandledrejection', (e) => {
            e.preventDefault();
            this._onStateError(e.reason?.message || '未知错误');
        });
    }

    _subscribeGlobalState() {
        this.state.subscribe('error', this._onStateError);
    }

    _onStateError(error) {
        if (!error) return;
        this.showToast(error, 'error');
    }

    _onReset() {
        const currentStage = this.state.getState().stage;

        this.state.setState({
            ...INITIAL_STATE,
            stage: 'ratio_select'
        });

        this.showToast('已重置', 'success');
    }

    showToast(message, type = 'info') {
        const toast = document.getElementById('toast');
        if (!toast) return;

        if (this._toastTimer) {
            clearTimeout(this._toastTimer);
            this._toastTimer = null;
        }

        toast.textContent = message;
        toast.className = 'toast';

        if (type === 'success') toast.classList.add('success');
        else if (type === 'error') toast.classList.add('error');
        else if (type === 'warning') toast.classList.add('warning');

        toast.classList.remove('hidden');
        toast.classList.add('toast-visible');

        this._toastTimer = setTimeout(() => {
            toast.classList.remove('toast-visible');
            toast.classList.add('hidden');
            this._toastTimer = null;
        }, TOAST_DURATION);
    }

    validateTransition(from, to) {
        if (from === to) return true;
        const allowed = VALID_TRANSITIONS[from];
        return allowed ? allowed.includes(to) : false;
    }
}

const app = new App();
document.addEventListener('DOMContentLoaded', () => app.init());

export default app;

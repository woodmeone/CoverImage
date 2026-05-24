const TEMPLATE_OPTIONS = [
    { value: 'A', label: 'A - 左图右文/上图下文' },
    { value: 'B', label: 'B - 上图下文/满版竖排' },
    { value: 'C', label: 'C - 大字报型' },
    { value: 'D', label: 'D - 电影感型' },
    { value: 'E', label: 'E - 暗色科技拼贴风' }
];

const COLOR_SCHEME_OPTIONS = [
    { value: 'dark_tech', label: '暗夜科技' },
    { value: 'midnight_gold', label: '暗夜金' },
    { value: 'midnight_blue', label: '午夜蓝' },
    { value: 'warm_orange', label: '暖阳橙' },
    { value: 'pure_white', label: '纯净白' },
    { value: 'sakura_pink', label: '樱花粉' },
    { value: 'vintage_paper', label: '复古纸' }
];

const TYPOGRAPHY_OPTIONS = [
    { value: 'gothic_bold', label: '哥特粗体' },
    { value: 'sans_serif', label: '无衬线' },
    { value: 'rounded', label: '圆体' },
    { value: 'serif', label: '衬线体' }
];

const TEXTURE_OPTIONS = [
    { value: 'pixel_grid', label: '像素网格' },
    { value: 'subtle_grain', label: '细微颗粒' },
    { value: 'paper_texture', label: '纸张纹理' },
    { value: 'halftone', label: '半调网点' },
    { value: 'noise_overlay', label: '噪点叠加' },
    { value: 'vintage_worn', label: '复古磨损' }
];

const VALIDATION_RULES = {
    primary_copy: { maxLength: 8, message: '一级文案不能超过8个字' },
    secondary_copy: { maxLength: 20, message: '二级文案不能超过20个字' },
    subject_element: { maxLength: 50, message: '主体元素不能超过50个字' }
};

const FIELD_MAP = {
    'primary-copy': 'primary_copy',
    'secondary-copy': 'secondary_copy',
    'template-select': 'template',
    'color-select': 'color_scheme',
    'typography-select': 'typography',
    'texture-select': 'texture',
    'subject-element': 'subject_element'
};

const SELECT_OPTIONS_MAP = {
    'template-select': TEMPLATE_OPTIONS,
    'color-select': COLOR_SCHEME_OPTIONS,
    'typography-select': TYPOGRAPHY_OPTIONS,
    'texture-select': TEXTURE_OPTIONS
};

class FormEditor {
    constructor(state) {
        this.state = state;
        this._elements = {};
        this._hintElements = {};
        this._onStageChange = this._onStageChange.bind(this);
        this._onAnalysisChange = this._onAnalysisChange.bind(this);
        this._onInputChange = this._onInputChange.bind(this);
    }

    init() {
        this._cacheDOM();
        this._populateSelects();
        this._bindEvents();
        this._subscribeState();
    }

    _cacheDOM() {
        this._section = document.getElementById('form-section');
        this._actionSection = document.getElementById('action-section');
        this._generateBtn = document.getElementById('generate-btn');

        this._elements = {
            primary_copy: document.getElementById('primary-copy'),
            secondary_copy: document.getElementById('secondary-copy'),
            template: document.getElementById('template-select'),
            color_scheme: document.getElementById('color-select'),
            typography: document.getElementById('typography-select'),
            texture: document.getElementById('texture-select'),
            subject_element: document.getElementById('subject-element')
        };

        this._hintElements = {
            primary_copy: document.getElementById('primary-copy-hint'),
            secondary_copy: document.getElementById('secondary-copy-hint'),
            subject_element: document.getElementById('subject-element-hint')
        };
    }

    _populateSelects() {
        for (const [selectId, options] of Object.entries(SELECT_OPTIONS_MAP)) {
            const select = this._elements[FIELD_MAP[selectId]];
            if (!select) continue;
            select.innerHTML = '';
            for (const opt of options) {
                const option = document.createElement('option');
                option.value = opt.value;
                option.textContent = opt.label;
                select.appendChild(option);
            }
        }
    }

    _bindEvents() {
        for (const [fieldKey, el] of Object.entries(this._elements)) {
            if (!el) continue;
            el.addEventListener('input', this._onInputChange);
            el.addEventListener('change', this._onInputChange);
        }

        if (this._generateBtn) {
            this._generateBtn.addEventListener('click', () => this._onGenerate());
        }
    }

    _subscribeState() {
        this.state.subscribe('stage', this._onStageChange);
        this.state.subscribe('analysis', this._onAnalysisChange);
    }

    _onStageChange(stage) {
        if (stage === 'form_edit') {
            this._section.classList.remove('disabled');
            if (this._actionSection) {
                this._actionSection.classList.remove('disabled');
            }
        } else {
            this._section.classList.add('disabled');
            if (this._actionSection) {
                this._actionSection.classList.add('disabled');
            }
        }
    }

    _onAnalysisChange(analysis) {
        if (!analysis || !analysis.recommendation) return;
        this._fillForm(analysis.recommendation);
    }

    _fillForm(recommendation) {
        const fieldValues = {
            primary_copy: recommendation.primary_copy || '',
            secondary_copy: recommendation.secondary_copy || '',
            template: recommendation.template || '',
            color_scheme: recommendation.color_scheme || '',
            typography: recommendation.typography || '',
            texture: recommendation.texture || '',
            subject_element: recommendation.subject_element || ''
        };

        for (const [fieldKey, value] of Object.entries(fieldValues)) {
            const el = this._elements[fieldKey];
            if (!el) continue;

            if (el.tagName === 'SELECT') {
                const optionExists = Array.from(el.options).some(opt => opt.value === value);
                el.value = optionExists ? value : el.options[0]?.value || '';
            } else {
                el.value = value;
            }
        }

        this._clearAllHints();
        this._syncFormToState();
    }

    _onInputChange(e) {
        const el = e.target;
        const domId = el.id;
        const fieldKey = FIELD_MAP[domId];
        if (!fieldKey) return;

        if (VALIDATION_RULES[fieldKey]) {
            this._validateField(fieldKey, el.value);
        }

        this._syncFormToState();
    }

    _validateField(fieldKey, value) {
        const rule = VALIDATION_RULES[fieldKey];
        if (!rule) return;

        const hintEl = this._hintElements[fieldKey];
        if (!hintEl) return;

        if (value.length > rule.maxLength) {
            hintEl.textContent = rule.message;
            hintEl.classList.add('error');
            hintEl.classList.remove('hidden');
        } else {
            hintEl.textContent = '';
            hintEl.classList.remove('error');
            hintEl.classList.add('hidden');
        }
    }

    _clearAllHints() {
        for (const hintEl of Object.values(this._hintElements)) {
            if (!hintEl) continue;
            hintEl.textContent = '';
            hintEl.classList.remove('error');
            hintEl.classList.add('hidden');
        }
    }

    _syncFormToState() {
        const form = {};
        for (const [fieldKey, el] of Object.entries(this._elements)) {
            if (!el) continue;
            form[fieldKey] = el.value;
        }
        this.state.setState({ form });
    }

    _onGenerate() {
        const hasErrors = Object.entries(VALIDATION_RULES).some(([fieldKey, rule]) => {
            const el = this._elements[fieldKey];
            if (!el) return false;
            return el.value.length > rule.maxLength;
        });

        if (hasErrors) return;

        const hasEmpty = Object.entries(this._elements).some(([, el]) => {
            if (!el) return false;
            return !el.value.trim();
        });

        if (hasEmpty) return;

        this.state.setState({ stage: 'generating' });
    }

    destroy() {
        for (const [, el] of Object.entries(this._elements)) {
            if (!el) continue;
            el.removeEventListener('input', this._onInputChange);
            el.removeEventListener('change', this._onInputChange);
        }
        this.state.unsubscribe('stage', this._onStageChange);
        this.state.unsubscribe('analysis', this._onAnalysisChange);
    }
}

export { FormEditor, TEMPLATE_OPTIONS, COLOR_SCHEME_OPTIONS, TYPOGRAPHY_OPTIONS, TEXTURE_OPTIONS };

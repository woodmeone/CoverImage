const RATIO_CONFIG = [
    { value: '4:3', label: '横版', platform: 'B站/抖音' },
    { value: '3:4', label: '竖版', platform: '小红书' },
    { value: '1:1', label: '方形', platform: '全平台' },
    { value: '16:9', label: '宽屏', platform: 'YouTube' }
];

class RatioSelector {
    constructor(state) {
        this.state = state;
        this.buttons = [];
        this._onRatioChange = this._onRatioChange.bind(this);
        this._onButtonClick = this._onButtonClick.bind(this);
    }

    init() {
        this.section = document.getElementById('ratio-section');
        this.buttons = Array.from(this.section.querySelectorAll('.ratio-btn'));
        this.uploadSection = document.getElementById('upload-section');

        this.buttons.forEach(btn => {
            btn.addEventListener('click', this._onButtonClick);
        });

        this.state.subscribe('ratio', this._onRatioChange);
    }

    _onButtonClick(e) {
        const btn = e.currentTarget;
        const ratio = btn.dataset.ratio;
        if (!ratio) return;

        this.buttons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        this.state.setState({
            ratio,
            stage: 'file_upload'
        });

        if (this.uploadSection) {
            this.uploadSection.classList.remove('disabled');
        }
    }

    _onRatioChange(newValue) {
        if (newValue === null) {
            this.buttons.forEach(b => b.classList.remove('active'));
            if (this.uploadSection) {
                this.uploadSection.classList.add('disabled');
            }
        }
    }

    destroy() {
        this.buttons.forEach(btn => {
            btn.removeEventListener('click', this._onButtonClick);
        });
        this.state.unsubscribe('ratio', this._onRatioChange);
    }
}

export { RatioSelector, RATIO_CONFIG };

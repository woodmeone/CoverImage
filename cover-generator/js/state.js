const INITIAL_STATE = {
    stage: 'ratio_select',
    ratio: null,
    file: null,
    analysis: null,
    form: null,
    result: null,
    error: null,
    loading: {}
};

class StateManager {
    constructor() {
        this._state = { ...INITIAL_STATE };
        this._listeners = new Map();
    }

    getState() {
        return { ...this._state };
    }

    setState(updates) {
        const prev = { ...this._state };
        this._state = { ...this._state, ...updates };
        this._notify(prev);
    }

    subscribe(key, callback) {
        if (!this._listeners.has(key)) {
            this._listeners.set(key, []);
        }
        this._listeners.get(key).push(callback);
    }

    unsubscribe(key, callback) {
        const listeners = this._listeners.get(key);
        if (listeners) {
            const idx = listeners.indexOf(callback);
            if (idx > -1) listeners.splice(idx, 1);
        }
    }

    _notify(prev) {
        for (const changedKey of Object.keys(this._state)) {
            if (this._state[changedKey] !== prev[changedKey]) {
                const listeners = this._listeners.get(changedKey);
                if (listeners) {
                    listeners.forEach(cb => cb(this._state[changedKey], prev[changedKey]));
                }
            }
        }
    }
}

export { StateManager, INITIAL_STATE };

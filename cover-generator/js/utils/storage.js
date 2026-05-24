const STORAGE_KEYS = {
    API_CONFIG: 'cover_generator_api_config',
    USER_PROFILE: 'cover_generator_user_profile',
    PREFERENCES: 'cover_generator_preferences'
};

const DEFAULT_USER_PROFILE = {
    templates: { A: 0, B: 0, C: 0, D: 0, E: 0 },
    colorSchemes: {},
    contentTypes: {},
    emotions: {},
    history: [],
    meta: {
        createdAt: Date.now(),
        updatedAt: Date.now(),
        totalGenerations: 0
    }
};

const DEFAULT_PREFERENCES = {
    ui: {
        showTips: true,
        autoDownload: false
    }
};

class Storage {
    get(key) {
        try {
            const val = localStorage.getItem(key);
            return val ? JSON.parse(val) : null;
        } catch {
            return null;
        }
    }

    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch {}
    }

    remove(key) {
        try {
            localStorage.removeItem(key);
        } catch {}
    }

    saveApiConfig(config) {
        this.set(STORAGE_KEYS.API_CONFIG, {
            ...config,
            lastUpdated: Date.now()
        });
    }

    loadApiConfig() {
        return this.get(STORAGE_KEYS.API_CONFIG);
    }

    clearApiConfig() {
        this.remove(STORAGE_KEYS.API_CONFIG);
    }

    loadUserProfile() {
        const data = this.get(STORAGE_KEYS.USER_PROFILE);
        if (data) return data;
        return {
            templates: { ...DEFAULT_USER_PROFILE.templates },
            colorSchemes: { ...DEFAULT_USER_PROFILE.colorSchemes },
            contentTypes: { ...DEFAULT_USER_PROFILE.contentTypes },
            emotions: { ...DEFAULT_USER_PROFILE.emotions },
            history: [...DEFAULT_USER_PROFILE.history],
            meta: {
                createdAt: Date.now(),
                updatedAt: Date.now(),
                totalGenerations: 0
            }
        };
    }

    updateUserProfile(updates) {
        const profile = this.loadUserProfile();
        this.set(STORAGE_KEYS.USER_PROFILE, {
            ...profile,
            ...updates,
            meta: {
                ...profile.meta,
                updatedAt: Date.now()
            }
        });
    }

    addHistoryItem(item) {
        const profile = this.loadUserProfile();
        profile.history.unshift(item);
        if (profile.history.length > 20) {
            profile.history = profile.history.slice(0, 20);
        }
        profile.meta.totalGenerations++;
        this.set(STORAGE_KEYS.USER_PROFILE, {
            ...profile,
            meta: {
                ...profile.meta,
                updatedAt: Date.now()
            }
        });
    }

    loadPreferences() {
        const data = this.get(STORAGE_KEYS.PREFERENCES);
        if (data) return data;
        return {
            ui: {
                showTips: DEFAULT_PREFERENCES.ui.showTips,
                autoDownload: DEFAULT_PREFERENCES.ui.autoDownload
            }
        };
    }

    savePreferences(preferences) {
        this.set(STORAGE_KEYS.PREFERENCES, preferences);
    }
}

export default Storage;
export { STORAGE_KEYS, DEFAULT_USER_PROFILE, DEFAULT_PREFERENCES };

# 本地存储工具

> 基于 data-model.md + api-design.md 拆分
> 每个Feature 1-2小时可完成

## F-005: 本地存储工具
- status: pending
- category: api
- priority: P0
- complexity: simple
- depends: []
- 审查上限: 1 轮
- auditor_status: skipped
- auditor_rounds: 0
- auditor_summary: ""
- e2e_journeys: []

### 实现要点
- 封装 localStorage 操作
- API配置的存储和读取
- 用户档案（飞轮学习）的存储和读取
- 用户偏好的存储和读取
- 数据序列化和反序列化

### 存储键定义
```javascript
const STORAGE_KEYS = {
  API_CONFIG: 'cover_generator_api_config',
  USER_PROFILE: 'cover_generator_user_profile',
  PREFERENCES: 'cover_generator_preferences'
};
```

### 接口定义
```javascript
// utils/storage.js

// ===== API配置 =====

/**
 * 保存API配置
 * @param {ApiConfig} config
 */
function saveApiConfig(config) {
  localStorage.setItem(STORAGE_KEYS.API_CONFIG, JSON.stringify({
    ...config,
    lastUpdated: Date.now()
  }));
}

/**
 * 加载API配置
 * @returns {ApiConfig | null}
 */
function loadApiConfig() {
  const data = localStorage.getItem(STORAGE_KEYS.API_CONFIG);
  return data ? JSON.parse(data) : null;
}

/**
 * 清除API配置
 */
function clearApiConfig() {
  localStorage.removeItem(STORAGE_KEYS.API_CONFIG);
}

// ===== 用户档案（飞轮学习）=====

/**
 * 加载用户档案
 * @returns {UserProfile}
 */
function loadUserProfile() {
  const data = localStorage.getItem(STORAGE_KEYS.USER_PROFILE);
  if (data) {
    return JSON.parse(data);
  }
  // 返回默认档案
  return {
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
}

/**
 * 更新用户档案
 * @param {Partial<UserProfile>} updates
 */
function updateUserProfile(updates) {
  const profile = loadUserProfile();
  const updated = {
    ...profile,
    ...updates,
    meta: {
      ...profile.meta,
      updatedAt: Date.now()
    }
  };
  localStorage.setItem(STORAGE_KEYS.USER_PROFILE, JSON.stringify(updated));
}

/**
 * 记录一次生成历史
 * @param {HistoryItem} item
 */
function addHistoryItem(item) {
  const profile = loadUserProfile();
  profile.history.unshift(item);
  // 保留最近20条
  if (profile.history.length > 20) {
    profile.history = profile.history.slice(0, 20);
  }
  profile.meta.totalGenerations++;
  updateUserProfile(profile);
}

// ===== 用户偏好 =====

/**
 * 加载用户偏好
 * @returns {UserPreferences}
 */
function loadPreferences() {
  const data = localStorage.getItem(STORAGE_KEYS.PREFERENCES);
  return data ? JSON.parse(data) : {
    ui: {
      showTips: true,
      autoDownload: false
    }
  };
}

/**
 * 保存用户偏好
 * @param {UserPreferences} preferences
 */
function savePreferences(preferences) {
  localStorage.setItem(STORAGE_KEYS.PREFERENCES, JSON.stringify(preferences));
}
```

### 验收标准
- [ ] API配置存储/读取正确
- [ ] 用户档案存储/读取正确
- [ ] 用户偏好存储/读取正确
- [ ] 历史记录限制20条
- [ ] 默认值返回正确
- [ ] JSON序列化/反序列化正确

### 审查记录
| 轮次 | 日期 | 结果 | 摘要 |
|------|------|------|------|
| - | - | - | - |

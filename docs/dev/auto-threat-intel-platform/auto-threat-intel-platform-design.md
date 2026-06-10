---
feature: auto-threat-intel-platform
design_version: 1
generated_by: architect-planner
generated_at: "2026-06-10T20:30:00+08:00"
based_on: requirements v1
---

# 技术设计文档：中汽威胁情报平台

## 1. 系统架构概览

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Frontend (React + AntD)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐    │
│  │Dashboard │  │ThreatIntel│  │   Alert  │  │ User Management  │    │
│  │   Page   │  │   Pages  │  │  Center  │  │     Pages        │    │
│  └─────┬────┘  └────┬─────┘  └────┬─────┘  └────────┬─────────┘    │
│        └────────────┼──────────────┼─────────────────┘              │
│                     │              │                                │
│              ┌──────┴──────────────┴────────┐                       │
│              │    Layout / Theme Provider    │                       │
│              │  (Ant Design ConfigProvider)  │                       │
│              └───────────────┬───────────────┘                       │
│                              │ HTTP (Axios + JWT)                    │
└──────────────────────────────┼───────────────────────────────────────┘
                               │
┌──────────────────────────────┼───────────────────────────────────────┐
│                    Nginx (Reverse Proxy)                             │
│                              │                                       │
│              ┌───────────────┴───────────────┐                       │
│         Backend (Django REST Framework)       │                       │
│  ┌──────────┐ ┌──────────┐ ┌──────┐ ┌──────┐ │                       │
│  │   users  │ │threat_int│ │alert │ │collect│ │                       │
│  │   App    │ │  el App  │ │ App  │ │or App │ │                       │
│  └────┬─────┘ └────┬─────┘ └──┬───┘ └───┬──┘ │                       │
│       │            │          │          │    │                       │
│  ┌────┴────────────┴──────────┴──────────┴──┐ │                       │
│  │         Django REST Framework             │ │                       │
│  │   (Auth: JWT + Session, Permissions)      │ │                       │
│  └───────────────────┬───────────────────────┘ │                       │
│                      │                          │                       │
│  ┌───────────────────┴───────────────────────┐ │                       │
│  │           Celery (Async Tasks)             │ │                       │
│  │   (Import processing, data collection)     │ │                       │
│  └───────────────────┬───────────────────────┘ │                       │
└──────────────────────┼──────────────────────────┘
                       │
          ┌────────────┴────────────┐
          │  PostgreSQL 15+         │  Redis 7+
          │  (持久化存储)            │  (缓存/队列/Session)
          └─────────────────────────┘
```

### 架构决策记录

| 决策 | 选择 | 理由 |
|------|------|------|
| 前端构建 | Vite | 开发 HMR 快速，构建体积小 |
| 状态管理 | Zustand | 轻量、TypeScript 友好，比 Redux 简洁 |
| 图表库 | @ant-design/charts | 基于 G2Plot，原生支持 AntD 主题切换 |
| API 文档 | drf-spectacular | OpenAPI 3.0 标准，配合 Swagger UI |
| 任务队列 | Celery + Redis | 成熟稳定，适合 Python 项目 |
| 认证 | JWT + Session 双模式 | 兼顾前后端分离和 Django Admin 兼容 |

## 2. 后端 Django App 设计

### 2.1 App 结构

```
backend/
├── config/                    # Django 项目配置
│   ├── settings/
│   │   ├── base.py            # 基础配置
│   │   ├── dev.py             # 开发环境
│   │   ├── test.py            # 测试环境
│   │   └── prod.py            # 生产环境
│   ├── urls.py                # 根路由
│   └── wsgi.py / asgi.py
├── apps/
│   ├── users/                 # 用户与认证
│   │   ├── models.py          # User, Role, Permission
│   │   ├── serializers.py
│   │   ├── views.py           # LoginView, UserViewSet
│   │   ├── urls.py
│   │   ├── permissions.py     # 自定义权限
│   │   └── auth.py            # JWT + Session 混合认证
│   ├── threat_intel/          # 威胁情报核心
│   │   ├── models.py          # ThreatIntel, IOC, Tag
│   │   ├── serializers.py
│   │   ├── views.py           # ThreatIntelViewSet
│   │   ├── urls.py
│   │   ├── filters.py         # 高级筛选
│   │   └── signals.py         # 情报创建 → 告警检测
│   ├── alerts/                # 告警管理
│   │   ├── models.py          # AlertRule, Alert
│   │   ├── serializers.py
│   │   ├── views.py           # AlertViewSet, RuleViewSet
│   │   ├── urls.py
│   │   └── tasks.py           # Celery 告警检查任务
│   ├── dashboard/             # 态势统计
│   │   ├── views.py           # 聚合统计 API
│   │   └── urls.py
│   └── collector/             # 情报采集
│       ├── models.py          # ImportTask, ImportRecord
│       ├── serializers.py
│       ├── views.py           # ImportView
│       ├── urls.py
│       ├── parsers.py         # CSV/JSON/Excel 解析器
│       └── tasks.py           # Celery 导入任务
└── docker/                    # Docker 配置
    ├── Dockerfile
    ├── entrypoint.sh
    └── nginx/
        └── default.conf
```

### 2.2 数据模型设计

#### User & Auth

```
User (Django AbstractUser 扩展)
├── id: UUID (PK)
├── username: CharField
├── email: EmailField
├── password: CharField
├── role: ForeignKey → Role
├── is_active: BooleanField
├── avatar: URLField (nullable)
├── theme_preference: CharField (light/dark/system)
├── created_at: DateTimeField
└── updated_at: DateTimeField

Role
├── id: UUID (PK)
├── name: CharField (unique: admin/analyst/viewer)
├── description: TextField
├── permissions: ManyToManyField → Permission
└── is_system: BooleanField (不可删除的系统角色)

Permission (Django Permission 扩展)
├── id: UUID (PK)
├── codename: CharField (unique)
├── name: CharField
├── module: CharField (users/threat_intel/alerts/...)
└── action: CharField (view/add/change/delete)

AuditLog
├── id: UUID (PK)
├── user: ForeignKey → User
├── action: CharField
├── module: CharField
├── object_id: CharField
├── object_repr: CharField
├── detail: JSONField
├── ip_address: GenericIPAddressField
└── created_at: DateTimeField (auto, indexed)
```

#### Threat Intelligence

```
ThreatIntel
├── id: UUID (PK)
├── title: CharField(500)
├── description: TextField
├── threat_type: CharField (malware/phishing/apt/ransomware/ddos/其他)
├── severity: CharField (critical/high/medium/low)
├── source: CharField(200)
├── source_url: URLField (nullable)
├── status: CharField (new/investigation/confirmed/false_positive/closed)
├── affected_systems: TextField (JSON array, nullable)
├── tags: ManyToManyField → Tag
├── iocs: ManyToManyField → IOC
├── created_by: ForeignKey → User
├── updated_by: ForeignKey → User (nullable)
├── created_at: DateTimeField (auto, indexed)
├── updated_at: DateTimeField (auto)
└── closed_at: DateTimeField (nullable)

IOC (Indicators of Compromise)
├── id: UUID (PK)
├── ioc_type: CharField (ip/domain/url/hash_md5/hash_sha256/email/file)
├── value: CharField(500) (unique per type)
├── description: TextField (nullable)
├── confidence: IntegerField (0-100)
├── first_seen: DateTimeField
├── last_seen: DateTimeField
└── is_active: BooleanField (default=True)

Tag
├── id: UUID (PK)
├── name: CharField(50) (unique)
├── color: CharField(7) (#HEX color)
└── created_at: DateTimeField

ThreatIntelRelation (情报关联)
├── id: UUID (PK)
├── source_intel: ForeignKey → ThreatIntel
├── target_intel: ForeignKey → ThreatIntel
├── relation_type: CharField (similar/derived_from/related_to/blocked_by)
├── description: TextField (nullable)
└── created_at: DateTimeField
```

#### Alerts

```
AlertRule
├── id: UUID (PK)
├── name: CharField(200)
├── description: TextField (nullable)
├── conditions: JSONField   # [{field: "severity", operator: "eq", value: "critical"}]
├── enabled: BooleanField (default=True)
├── notify_roles: ManyToManyField → Role (哪些角色接收通知)
├── created_by: ForeignKey → User
├── created_at: DateTimeField
└── updated_at: DateTimeField

Alert
├── id: UUID (PK)
├── rule: ForeignKey → AlertRule (nullable)
├── title: CharField(500)
├── description: TextField
├── severity: CharField (critical/high/medium/low)
├── status: CharField (pending/processing/resolved/ dismissed)
├── related_intel: ForeignKey → ThreatIntel (nullable)
├── assigned_to: ForeignKey → User (nullable)
├── resolved_at: DateTimeField (nullable)
├── resolution_notes: TextField (nullable)
├── created_at: DateTimeField (auto, indexed)
└── updated_at: DateTimeField

Notification
├── id: UUID (PK)
├── user: ForeignKey → User
├── alert: ForeignKey → Alert (nullable)
├── title: CharField(500)
├── content: TextField
├── is_read: BooleanField (default=False)
├── notification_type: CharField (alert/system/import)
└── created_at: DateTimeField (auto, indexed)
```

#### Collector

```
ImportTask
├── id: UUID (PK)
├── file: FileField (原始上传文件)
├── file_type: CharField (csv/json/xlsx)
├── status: CharField (pending/processing/completed/failed)
├── total_rows: IntegerField (default=0)
├── success_rows: IntegerField (default=0)
├── failed_rows: IntegerField (default=0)
├── error_log: TextField (nullable)
├── created_by: ForeignKey → User
├── created_at: DateTimeField
├── started_at: DateTimeField (nullable)
└── completed_at: DateTimeField (nullable)
```

## 3. API 端点设计

所有 API 以 `/api/v1/` 为前缀。

### 3.1 认证 (Auth)

| 方法 | 端点 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/v1/auth/login/` | 登录（返回 JWT + Session） | 无 |
| POST | `/api/v1/auth/logout/` | 登出 | JWT/Session |
| POST | `/api/v1/auth/refresh/` | 刷新 JWT Token | JWT |
| GET  | `/api/v1/auth/me/` | 获取当前用户信息 | JWT/Session |
| PUT  | `/api/v1/auth/password/` | 修改密码 | JWT/Session |

### 3.2 用户管理 (Users)

| 方法 | 端点 | 说明 | 权限 |
|------|------|------|------|
| GET  | `/api/v1/users/` | 用户列表（分页） | admin |
| POST | `/api/v1/users/` | 创建用户 | admin |
| GET  | `/api/v1/users/{id}/` | 用户详情 | admin/self |
| PUT  | `/api/v1/users/{id}/` | 编辑用户 | admin/self |
| DELETE | `/api/v1/users/{id}/` | 删除用户 | admin |
| GET  | `/api/v1/roles/` | 角色列表 | admin |
| POST | `/api/v1/roles/` | 创建角色 | admin |
| GET  | `/api/v1/audit-logs/` | 审计日志列表（分页） | admin |

### 3.3 威胁情报 (Threat Intel)

| 方法 | 端点 | 说明 | 权限 |
|------|------|------|------|
| GET  | `/api/v1/threats/` | 情报列表（分页+排序+搜索+筛选） | 所有认证用户 |
| POST | `/api/v1/threats/` | 新增情报 | analyst+ |
| GET  | `/api/v1/threats/{id}/` | 情报详情（含关联 IOC） | 所有认证用户 |
| PUT  | `/api/v1/threats/{id}/` | 编辑情报 | analyst+ |
| PATCH | `/api/v1/threats/{id}/` | 部分更新情报 | analyst+ |
| DELETE | `/api/v1/threats/{id}/` | 删除情报 | admin |
| POST | `/api/v1/threats/{id}/relations/` | 添加关联 | analyst+ |
| GET  | `/api/v1/threats/{id}/relations/` | 获取关联情报 | 所有认证用户 |
| POST | `/api/v1/threats/{id}/comments/` | 添加评论 | analyst+ |
| GET  | `/api/v1/threats/batch-delete/` | 批量删除 | admin |
| POST | `/api/v1/tags/` | 创建标签 | analyst+ |
| GET  | `/api/v1/tags/` | 标签列表 | 所有认证用户 |
| DELETE | `/api/v1/tags/{id}/` | 删除标签 | analyst+ |

### 3.4 仪表盘 (Dashboard)

| 方法 | 端点 | 说明 | 权限 |
|------|------|------|------|
| GET  | `/api/v1/dashboard/summary/` | 今日概览（总数/告警/待处理） | 所有用户 |
| GET  | `/api/v1/dashboard/severity-distribution/` | 威胁等级分布 | 所有用户 |
| GET  | `/api/v1/dashboard/type-distribution/` | 威胁类型分布 TOP10 | 所有用户 |
| GET  | `/api/v1/dashboard/trend/?days=30` | 威胁趋势（按天聚合） | 所有用户 |
| GET  | `/api/v1/dashboard/recent-threats/` | 最新威胁列表 | 所有用户 |
| GET  | `/api/v1/dashboard/recent-alerts/` | 近期告警活动 | 所有用户 |
| GET  | `/api/v1/dashboard/source-distribution/` | 威胁来源统计 | 所有用户 |

### 3.5 告警 (Alerts)

| 方法 | 端点 | 说明 | 权限 |
|------|------|------|------|
| GET  | `/api/v1/alerts/` | 告警列表（分页+筛选+状态） | 所有用户 |
| GET  | `/api/v1/alerts/{id}/` | 告警详情 | 所有用户 |
| PATCH | `/api/v1/alerts/{id}/` | 更新告警状态（处理/关闭） | analyst+ |
| GET  | `/api/v1/alert-rules/` | 告警规则列表 | analyst+ |
| POST | `/api/v1/alert-rules/` | 创建告警规则 | analyst+ |
| PUT  | `/api/v1/alert-rules/{id}/` | 编辑告警规则 | analyst+ |
| DELETE | `/api/v1/alert-rules/{id}/` | 删除告警规则 | admin |
| GET  | `/api/v1/notifications/` | 我的通知列表 | JWT |
| GET  | `/api/v1/notifications/unread-count/` | 未读通知数 | JWT |
| PATCH | `/api/v1/notifications/{id}/read/` | 标记已读 | JWT |
| POST | `/api/v1/notifications/read-all/` | 全部标记已读 | JWT |

### 3.6 采集 (Collector)

| 方法 | 端点 | 说明 | 权限 |
|------|------|------|------|
| POST | `/api/v1/collector/import/` | 上传文件导入 | analyst+ |
| GET  | `/api/v1/collector/import-tasks/` | 导入任务历史 | analyst+ |
| GET  | `/api/v1/collector/import-tasks/{id}/` | 导入任务详情（含错误日志） | analyst+ |
| GET  | `/api/v1/collector/templates/` | 下载导入模板 | 所有用户 |

### 统一响应格式

```json
{
  "success": true,
  "data": { ... },
  "message": null,
  "meta": {
    "page": 1,
    "page_size": 20,
    "total": 100
  }
}
```

## 4. 前端架构设计

### 4.1 路由设计

```
/                            → 重定向到 /dashboard
/dashboard                   → 威胁态势总览仪表盘
/threats                     → 情报列表
/threats/new                 → 新增情报
/threats/:id                 → 情报详情
/threats/:id/edit            → 编辑情报
/alerts                      → 告警列表
/alerts/:id                  → 告警详情
/alert-rules                 → 告警规则配置
/collector                   → 情报采集/导入
/collector/history           → 导入历史
/users                       → 用户管理 (admin)
/users/:id                   → 用户详情/编辑 (admin)
/roles                       → 角色管理 (admin)
/audit-logs                  → 审计日志 (admin)
/profile                     → 个人中心
/settings                    → 系统设置
/login                       → 登录页
/404                         → 404
```

### 4.2 组件树

```
App
├── ThemeProvider (Antd ConfigProvider)
│   └── AuthProvider (认证状态)
│       └── Router
│           ├── LoginPage
│           └── AppLayout (已登录)
│               ├── Sidebar (导航菜单)
│               ├── Header
│               │   ├── Breadcrumb
│               │   ├── ThemeSwitch (主题切换按钮)
│               │   ├── NotificationBell (未读通知数)
│               │   └── UserDropdown (个人信息/登出)
│               └── Content
│                   ├── DashboardPage
│                   │   ├── StatCards (数字卡片)
│                   │   ├── SeverityChart (等级分布环图)
│                   │   ├── TrendChart (趋势折线图)
│                   │   ├── TypeRanking (类型排行)
│                   │   └── RecentList (最新情报列表)
│                   ├── ThreatListPage
│                   │   ├── SearchBar
│                   │   ├── FilterPanel (高级筛选)
│                   │   ├── BatchActions (批量操作栏)
│                   │   └── ThreatTable (分页表格)
│                   ├── ThreatDetailPage
│                   │   ├── BasicInfo (基本信息)
│                   │   ├── IocList (IOC 列表)
│                   │   ├── RelationGraph (关联图)
│                   │   ├── CommentSection (评论)
│                   │   └── ActivityLog (操作日志)
│                   ├── AlertCenterPage
│                   │   ├── AlertTable
│                   │   └── AlertDetailDrawer
│                   ├── CollectorPage
│                   │   ├── UploadZone (上传区域)
│                   │   ├── FieldMapping (字段映射)
│                   │   └── ImportPreview (导入预览)
│                   └── UserManagementPage
│                       ├── UserTable
│                       └── UserFormModal
```

### 4.3 状态管理 (Zustand Store)

```typescript
// Store 拆分
interface AuthStore {
  user: User | null;
  token: string | null;
  permissions: string[];
  login: (creds) => Promise<void>;
  logout: () => void;
  hasPermission: (codename: string) => boolean;
}

interface ThemeStore {
  mode: 'light' | 'dark';
  toggle: () => void;
  setMode: (mode: 'light' | 'dark') => void;
  init: () => void; // 从 localStorage / 用户设置 / 系统偏好初始化
}

interface NotificationStore {
  count: number;
  notifications: Notification[];
  fetchUnreadCount: () => Promise<void>;
  fetchList: () => Promise<void>;
  markRead: (id: string) => Promise<void>;
}

// 页面级数据用 React Query / useSWR 模式，不存入全局 store
```

### 4.4 主题切换方案

Ant Design 5.x 的 `ConfigProvider` 配合 `theme.algorithm` 实现：

```typescript
// theme.ts
import { theme } from 'antd';

export const getThemeConfig = (mode: 'light' | 'dark') => ({
  algorithm: mode === 'dark' ? theme.darkAlgorithm : theme.defaultAlgorithm,
  token: {
    colorPrimary: '#1677ff',
    borderRadius: 6,
    // 自定义 token
  },
  components: {
    Menu: {
      // 菜单自定义样式
    },
  },
});

// 切换流程：
// 1. ThemeStore.toggle() 更新 mode
// 2. ConfigProvider 接收新的 theme 配置
// 3. CSS Variables 更新（用于 ECharts 等第三方组件）
// 4. 偏好持久化到 localStorage + 用户设置 API
```

## 5. 认证与权限流程

### 5.1 JWT 认证流程

```
Login:
1. POST /auth/login/ → 验证用户名密码
2. 返回 access_token (15min) + refresh_token (7d) + session_id
3. 前端存储 tokens (httpOnly cookie 优先, 否则 localStorage)
4. Axios 拦截器自动附加 Authorization: Bearer {access_token}

Token Refresh:
1. Axios 拦截器检测 401
2. 自动调用 /auth/refresh/ 获取新 access_token
3. 重试原始请求
4. 刷新失败 → 跳转登录页

Session 兼容:
- Django Session 认证用于 Django Admin
- API 层通过自定义认证类同时支持 JWT 和 Session
- drf-spectacular 自动生成 OpenAPI 文档
```

### 5.2 权限校验

```python
# 后端 - 自定义权限类
class RolePermission(permissions.BasePermission):
    def has_permission(self, request, view):
        required_perm = getattr(view, 'required_permission', None)
        if not required_perm:
            return True
        return request.user.role.permissions.filter(
            codename=required_perm
        ).exists()

# 前端 - 权限组件
function RequirePermission({ codename, children }) {
  const { hasPermission } = useAuthStore();
  if (!hasPermission(codename)) return <Forbidden />;
  return children;
}
```

## 6. 数据流说明

### 6.1 情报创建 → 告警检测

```
用户提交情报表单
  → POST /api/v1/threats/ (含 JWT)
  → ViewSet.create() 校验 + 保存
  → Django Signal: post_save
    → 遍历所有启用的 AlertRule
    → 匹配 conditions JSON 条件
    → 匹配 → 创建 Alert + Notification (批量)
  → 返回情报数据 + 关联告警信息
  → 前端更新列表 / 显示成功提示
```

### 6.2 文件导入流程

```
用户上传 CSV 文件
  → POST /api/v1/collector/import/ (multipart)
  → View 接收文件 → 创建 ImportTask (status=pending)
  → 返回 task_id
  → Celery Task 异步处理:
    1. 解析文件 (pandas/自定义 parser)
    2. 逐行校验 + 去重检测
    3. 批量写入 ThreatIntel
    4. 更新 ImportTask (success_rows/failed_rows)
  → 前端轮询 GET /import-tasks/{id}/ 获取进度
  → 完成 → 显示结果详情 (成功/失败/错误日志)
```

## 7. 部署架构 (Docker Compose)

```yaml
version: '3.8'
services:
  nginx:
    image: nginx:alpine
    volumes:
      - ./docker/nginx/default.conf:/etc/nginx/conf.d/default.conf
      - static_volume:/app/static
    ports:
      - "80:80"
    depends_on:
      - backend
    networks:
      - app_network

  backend:
    build: ./backend
    env_file: .env
    volumes:
      - ./backend:/app
      - static_volume:/app/static
    depends_on:
      - db
      - redis
    networks:
      - app_network

  celery:
    build: ./backend
    command: celery -A config worker -l info
    env_file: .env
    depends_on:
      - backend
      - redis
    networks:
      - app_network

  db:
    image: postgres:15-alpine
    env_file: .env
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - app_network

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    networks:
      - app_network

volumes:
  postgres_data:
  redis_data:
  static_volume:

networks:
  app_network:
    driver: bridge
```

## 8. 目录结构总览

```
auto-threat-intel-platform/
├── frontend/                    # React 前端
│   ├── src/
│   │   ├── components/          # 通用组件
│   │   │   ├── layout/          # AppLayout, Sidebar, Header
│   │   │   └── common/         # StatCard, FilterPanel, etc.
│   │   ├── pages/               # 页面组件
│   │   │   ├── dashboard/
│   │   │   ├── threats/
│   │   │   ├── alerts/
│   │   │   ├── collector/
│   │   │   ├── users/
│   │   │   └── login/
│   │   ├── services/            # API 调用 (Axios)
│   │   ├── stores/              # Zustand stores
│   │   ├── hooks/               # 自定义 hooks
│   │   ├── types/               # TypeScript 类型
│   │   ├── utils/               # 工具函数
│   │   ├── theme/               # 主题配置
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/                     # Django 后端
│   ├── config/                  # 项目配置
│   │   └── settings/
│   ├── apps/
│   │   ├── users/
│   │   ├── threat_intel/
│   │   ├── alerts/
│   │   ├── dashboard/
│   │   └── collector/
│   ├── manage.py
│   ├── requirements.txt
│   └── docker/
├── docker-compose.yml
├── .env.example
└── docs/dev/auto-threat-intel-platform/
    ├── auto-threat-intel-platform-requirements.md
    ├── auto-threat-intel-platform-design.md
    └── auto-threat-intel-platform-tasks.md
```

## 1. 架构设计

```mermaid
graph TD
    A[用户浏览器] --> B[React前端应用]
    B --> C[Supabase SDK]
    C --> D[Supabase服务]
    B --> E[批量导出服务]
    E --> F[Ali API服务]
    
    subgraph "前端层"
        B
    end
    
    subgraph "服务层"
        D
        E
    end
    
    subgraph "外部服务"
        F
    end
```

## 2. 技术描述

- 前端：React@18 + TypeScript + TailwindCSS@3 + Vite
- 初始化工具：vite-init
- 后端服务：Supabase（用于任务管理和状态存储）
- 状态管理：React Context + useReducer
- HTTP客户端：axios
- UI组件库：Ant Design@5

## 3. 路由定义

| 路由 | 用途 |
|-------|---------|
| / | 数据导出主页，包含筛选和导出功能 |
| /tasks | 任务管理页面，查看导出任务历史 |
| /status | 系统状态监控页面 |
| /login | 用户登录页面 |

## 4. API定义

### 4.1 导出任务API

**创建导出任务**
```
POST /api/export-tasks
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|-----------|-------------|-------------|-------------|
| start_date | string | false | 开始日期（YYYY-MM-DD） |
| end_date | string | false | 结束日期（YYYY-MM-DD） |
| campaign_ids | array | false | Campaign ID数组 |
| labels | array | false | 标签数组 |
| countries | array | false | 国家代码数组 |

响应参数：
| 参数名 | 类型 | 描述 |
|-----------|-------------|-------------|
| task_id | string | 任务唯一标识 |
| status | string | 任务状态（pending/processing/completed/failed） |
| total_count | number | 预估总数据量 |

### 4.2 任务状态API

**查询任务状态**
```
GET /api/export-tasks/:task_id
```

响应参数：
| 参数名 | 类型 | 描述 |
|-----------|-------------|-------------|
| task_id | string | 任务ID |
| status | string | 当前状态 |
| progress | number | 进度百分比 |
| current_page | number | 当前处理页码 |
| total_pages | number | 总页数 |
| download_url | string | 下载链接（完成后） |

### 4.3 Ali API批量调用

**获取Campaign数据**
```
GET /api/ali-campaigns
```

请求参数：
| 参数名 | 类型 | 必填 | 描述 |
|-----------|-------------|-------------|-------------|
| page | number | true | 页码，从1开始 |
| page_size | number | true | 每页大小（最大200） |
| filters | object | false | 筛选条件对象 |

## 5. 服务端架构

```mermaid
graph TD
    A[前端请求] --> B[API控制器层]
    B --> C[任务服务层]
    C --> D[数据获取服务]
    D --> E[Ali API客户端]
    C --> F[文件生成服务]
    F --> G[云存储]
    C --> H[数据库访问层]
    
    subgraph "服务端"
        B
        C
        D
        F
        H
    end
    
    subgraph "外部服务"
        E
        G
    end
```

## 6. 数据模型

### 6.1 数据模型定义

```mermaid
erDiagram
    EXPORT_TASK {
        string task_id PK
        string user_id FK
        string status
        object filters
        number total_count
        number current_progress
        string file_url
        timestamp created_at
        timestamp updated_at
        timestamp completed_at
    }
    
    USER {
        string user_id PK
        string email
        string role
        timestamp created_at
    }
    
    API_LOG {
        string log_id PK
        string task_id FK
        string api_endpoint
        number request_count
        number success_count
        timestamp created_at
    }
    
    USER ||--o{ EXPORT_TASK : creates
    EXPORT_TASK ||--o{ API_LOG : generates
```

### 6.2 数据定义语言

**导出任务表（export_tasks）**
```sql
-- 创建表
CREATE TABLE export_tasks (
    task_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    filters JSONB DEFAULT '{}',
    total_count INTEGER DEFAULT 0,
    current_progress INTEGER DEFAULT 0,
    file_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    FOREIGN KEY (user_id) REFERENCES auth.users(id)
);

-- 创建索引
CREATE INDEX idx_export_tasks_user_id ON export_tasks(user_id);
CREATE INDEX idx_export_tasks_status ON export_tasks(status);
CREATE INDEX idx_export_tasks_created_at ON export_tasks(created_at DESC);

-- 创建更新触发器
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_export_tasks_updated_at 
    BEFORE UPDATE ON export_tasks 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();
```

**API日志表（api_logs）**
```sql
-- 创建表
CREATE TABLE api_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID NOT NULL,
    api_endpoint VARCHAR(255) NOT NULL,
    request_count INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (task_id) REFERENCES export_tasks(task_id)
);

-- 创建索引
CREATE INDEX idx_api_logs_task_id ON api_logs(task_id);
CREATE INDEX idx_api_logs_created_at ON api_logs(created_at DESC);
```

### 6.3 Supabase权限设置

```sql
-- 基本读取权限
GRANT SELECT ON export_tasks TO anon;
GRANT SELECT ON api_logs TO anon;

-- 认证用户完整权限
GRANT ALL PRIVILEGES ON export_tasks TO authenticated;
GRANT ALL PRIVILEGES ON api_logs TO authenticated;

-- RLS策略（行级安全）
ALTER TABLE export_tasks ENABLE ROW LEVEL SECURITY;
ALTER TABLE api_logs ENABLE ROW LEVEL SECURITY;

-- 用户只能查看自己的任务
CREATE POLICY "用户查看自己的导出任务" ON export_tasks
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "用户创建自己的导出任务" ON export_tasks
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "用户更新自己的任务" ON export_tasks
    FOR UPDATE USING (auth.uid() = user_id);
```

## 7. 核心实现逻辑

### 7.1 分批拉取策略
```typescript
// 分批拉取实现
async function batchFetchCampaigns(filters: FilterParams): Promise<CampaignData[]> {
    const pageSize = 200;
    let allData: CampaignData[] = [];
    let page = 1;
    let hasMore = true;
    
    while (hasMore) {
        const response = await aliApi.getCampaigns({
            page,
            page_size: pageSize,
            ...filters
        });
        
        allData = allData.concat(response.data);
        hasMore = response.data.length === pageSize;
        page++;
        
        // 更新进度
        await updateTaskProgress(taskId, allData.length);
    }
    
    return allData;
}
```

### 7.2 错误处理机制
- 网络超时：自动重试3次，指数退避策略
- API限流：检测到限流时暂停30秒后重试
- 数据格式错误：记录错误日志，跳过异常数据
- 内存优化：大批量数据使用流式处理

### 7.3 性能优化
- 并发控制：同时最多3个请求，避免API限流
- 缓存策略：相同筛选条件的任务复用结果
- 文件压缩：导出文件使用ZIP压缩减少传输时间
- 断点续传：支持任务中断后从断点继续
# PotatoVN 完整操作手册

基于 potatovn.net 官方文档整理。

---

## 一、概述

PotatoVN 是 Windows 平台 Galgame 管理工具，核心功能：
- 自动扫描文件夹内的游戏，从多个数据库获取信息（封面、简介、tags、人物）
- 游戏存档云端同步（OneDrive、百度云同步盘、坚果云等）
- 压缩包自动解压 / 压缩
- 与 Bangumi 双向同步游玩状态
- 一键 LocaleEmulator 转区启动

官网：https://potatovn.net

---

## 二、安装

### 微软商店版（推荐）
从 Microsoft Store 安装：https://www.microsoft.com/store/apps/9P9CBKD5HR3W

### 侧载版
需手动下载更新包。更新无需等待微软审核，速度更快。代码签名单位为 SignPath Foundation。

### 手动安装
1. 下载依赖：https://1drv.ms/f/s!AqG5O7IPWb26g7JyVfOg1JnDV0PkGw?e=I305d2（备用：https://pan.baidu.com/s/1NREScvLgLMIHWH8FemD5Bw?pwd=qqcn）
2. ARM64 系统选 arm64 版本，其余选 x64
3. 下载本体：https://www.crxsoso.com/store/detail/9P9CBKD5HR3W
4. 先装依赖，再装本体

### 版本区别

| | 微软商店版 | 侧载版 |
|---|---|---|
| 更新方式 | 自动 | 手动 |
| 更新速度 | 慢3-4天 | 即时 |
| 签名 | 微软 | SignPath |

**两个版本数据不互通**，可共存。

**数据位置：**
- 商店版：`%LOCALAPPDATA%\Packages\37126GoldenPotato137.PotatoVN_8vtbc0gbd4jey\LocalState`
- 侧载版：`%LOCALAPPDATA%\Packages\37126GoldenPotato137.PotatoVN_wbnnev551gwxy\LocalState`

---

## 三、导入游戏

### 导入单个游戏
- 在「游戏」界面点击「添加游戏」→ 选择 `.exe` 或 `.bat`
- 或直接拖拽运行文件 / 文件夹到游戏界面

导入后可修改名称，在信息源中模糊搜索，或输入精确 ID 匹配。

### 批量导入（游戏库）
点击「游戏库」→「新增库」→ 选择文件夹。PotatoVN 自动扫描所有子文件夹。

**游戏识别规则：** 文件夹需包含 `.exe` + 至少一个：`.xp3`、`.arc`、`.dat`、`.ini`、`.dll`、`.txt`、`.pac`、`.noa`、`.sh`、`.bin`、`.pck`

**目录结构支持：**
- 单层：库/游戏A/exe、库/游戏B/exe
- 嵌套：库/游戏A/exe、库/二级库/游戏D/exe（需在设置中启用「递归搜索子目录」）

可在「设置 → 游戏库 → 游戏匹配规则」自定义识别条件。

### 修改游戏信息
右键游戏库 →「修改库」→ 批量编辑模式。可修改名称或 ID 后搜索，信息实时保存。支持 Ctrl/Shift 多选，Ctrl+A 全选。

### 相关设置
- 设置 → 下载行为 → 覆盖名字：是否用信息源名字覆盖本地名
- 设置 → 游戏库 → 忽略游戏查询结果：是否加入未搜到的游戏
- 设置 → 信息源 → Mixed：混合搜刮器优先级配置

---

## 四、信息源

### Bangumi (bgm.tv)
- 登录后可获取 NSFW 游戏完整信息
- 双向同步游玩状态
- 推荐使用 OAuth 快捷登录；备选 AccessToken 登录（在 https://next.bgm.tv/demo/access-token/create 获取 token）

### VNDB (vndb.org)
- 全球视觉小说数据库，数据为英文
- 无需额外配置

### 月幕 Galgame (ymgal.games)
- 国内 Galgame 资源社区，数据为中文
- 无需额外配置

### Cngal (cngal.org)
- 国产 Galgame 数据库，仅支持国产游戏

### Mixed（混合搜刮器）
结合 VNDB、Bangumi、月幕的数据。可在「设置 → 信息源 → Mixed」拖动调整优先级（如封面：VNDB→Bangumi→YmGal）。

### 获取游戏 ID
访问对应网站搜索游戏，从地址栏提取数字 ID。如 `https://bgm.tv/subject/62229` 中 ID 为 `62229`。

---

## 五、数据导入导出

### 导出
设置 → 其他设置 → 导出数据。生成 `PotatoVN_年-月-日.pvnExport.zip`。

### 导入
设置 → 其他设置 → 导入数据。选择 `xxxx.pvnExport.zip` 格式文件。

**重要：** 
- 导入前先导出备份现有数据
- 导入失败时 PotatoVN 会自动恢复旧配置
- zip 内文件结构：data.galgames.json、data.categoryGroups.json、data.dataStatus.json、data.galgameSources.json、data.staff.json、Images/
- zip 内文件必须在根目录，不能嵌套文件夹

### 手动复制数据
关闭 PotatoVN → 复制整个 LocalState 文件夹 → 粘贴到目标位置（**先删除目标旧文件，再粘贴**）

### 数据同步范围

| 方法 | 游戏列表 | 游戏库 | 分类 | 主页 | 设置 | 敏感数据 | 自动 | 跨电脑 |
|---|---|---|---|---|---|---|---|---|
| PotatoVN 服务器 | ✔ | ❌ | ❌ | ❌ | ❌ | ❌ | ✔ | ✔ |
| 导入导出 | ✔ | ✔ | ✔ | ✔ | ❌ | ❌ | ❌ | ✔ |
| 手动复制 | ✔ | ✔ | ✔ | ✔ | ❌ | ❌ | ❌ | ❓ |
| .PotatoVN 备份 | ✔ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✔ |

---

## 六、同步服务

### 官方免费服务器
- 默认 100MB 图片存储（约 1000 个游戏封面）
- 超出可邮件 goldenpotato137@gmail.com 申请扩容
- 已续费至 2027 年
- 推荐定期手动导出作为备份

### 使用
账户界面 → 登录（推荐 Bangumi 或用户名密码）→ 开启同步

### 自建服务器
需 Docker + S3 兼容存储（MinIO/R2/COS/七牛云）+ 公网服务器。

部署步骤：
1. `curl -O https://raw.githubusercontent.com/GoldenPotato137/PotatoVN/refs/heads/dev/GalgameManager.Server/docker-compose.yml`
2. 修改 docker-compose.yml 必填项
3. `mkdir data && sudo chown -R 1001:1001 ./data`
4. `sudo docker-compose up -d`
5. 客户端连接地址：`http://服务器IP:8080`

---

## 七、重要设置项

| 设置 | 位置 | 说明 |
|---|---|---|
| 递归搜索子目录 | 设置 → 游戏库 | 识别嵌套库结构 |
| 游戏匹配规则 | 设置 → 游戏库 | 自定义识别文件类型 |
| 覆盖名字 | 设置 → 下载行为 | 信息源名称覆盖本地 |
| 忽略游戏查询结果 | 设置 → 游戏库 | 加入未搜到的游戏 |
| Mixed 优先级 | 设置 → 信息源 → Mixed | 拖动调整各字段来源 |
| LocaleEmulator | 设置 → 游戏 | 转区启动路径 |
| 自动添加/移除 | 库设置 | 监控文件夹变化自动更新 |

---

## 八、.PotatoVN 备份文件
每个游戏根目录下的 `.PotatoVN` 文件夹，存储单个游戏的数据备份。可在设置中开关。可通过「一键移除所有.PotatoVN 备份文件」批量清理。

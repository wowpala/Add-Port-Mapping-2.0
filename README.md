# FortiGate VIP自动化配置工具

## 功能

批量配置多个FortiGate POP节点的VIP、VIP组和防火墙策略。

## 使用流程

### 1. 安装依赖

```powershell
pip install -r requirements.txt
```

### 2. 配置文件

复制 `config.json.template` 为 `config.json`,填入真实信息:

```json
{
  "pops": [
    {
      "name": "Beijing",
      "extip": "外部IP",
      "mappedip": "映射IP",
      "admin_url": "https://管理IP:端口/",
      "api_key": "API密钥",
      "vdom": "root",
      "firewall_policy_id": "策略ID"
    }
  ],
  "vip_group_name": "VIP组名称",
  "tenant_prefix": "租户前缀"
}
```

### 3. 运行程序

```powershell
python main.py
```

### 4. 选择POP

```
1. Beijing         - x.x.x.x
2. Shanghai        - x.x.x.x
3. Guangzhou       - x.x.x.x
4. 全部POP

请输入要配置的POP编号(多个用逗号分隔,例如: 1,2):
```

- 单个: `1`
- 多个: `1,2`
- 全部: `4`

### 5. 确认执行

```
📋 即将配置 2 个POP节点
📋 每个POP将创建 6 个VIP和 1 个VIP Group
📋 日志文件保存在 logs/ 目录

按Enter键开始配置...
```

### 6. 查看结果

```
POP: Beijing
  - VIP创建成功: 6
  - VIP Group创建: ✅ 成功
  - 防火墙策略更新: ✅ 成功
```

## 配置内容

每个POP将配置:

- **6个VIP**: 根据 `portmapping.csv` 生成
- **1个VIP Group**: 包含所有VIP
- **防火墙策略**: 将VIP Group添加到指定策略

## 日志

日志保存在 `logs/fortigate_config_YYYYMMDD_HHMMSS.log`

## 注意事项

⚠️ **重要**:
- `config.json` 包含敏感信息,不要提交到Git
- 首次使用建议在测试环境验证
- 配置前备份FortiGate配置

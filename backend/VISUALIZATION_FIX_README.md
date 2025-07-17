# 角色关系可视化修复指南

## 问题描述

在尝试生成角色关系可视化时，系统返回500内部服务器错误。错误发生在以下请求中：

```
POST http://localhost:3000/api/v1/visualizations/9/character_relationships 500 (Internal Server Error)
```

## 原因分析

经过检查，发现问题的根本原因是数据库中缺少必要的表结构：

1. 缺少 `characters` 表 - 用于存储小说角色信息
2. 缺少 `relationships` 表 - 用于存储角色之间的关系

可视化系统尝试从这些不存在的表中查询数据，导致服务器错误。

## 修复步骤

按照以下步骤修复问题：

### 1. 创建缺失的数据模型

已创建以下文件：

- `backend/app/models/character.py` - 定义Character模型
- `backend/app/models/relationship.py` - 定义Relationship模型

并更新了 `backend/app/models/__init__.py` 以导入这些新模型。

### 2. 创建缺失的数据库表

运行以下脚本创建缺失的数据库表：

```bash
cd backend
python create_missing_tables.py
```

### 3. 添加示例数据

为了测试可视化功能，可以添加一些示例角色和关系数据：

```bash
cd backend
python add_sample_characters.py
```

### 4. 测试可视化功能

运行以下脚本测试角色关系可视化功能：

```bash
cd backend
python test_character_relationships.py
```

## 文件说明

- `backend/app/models/character.py` - Character模型定义
- `backend/app/models/relationship.py` - Relationship模型定义
- `backend/create_missing_tables.py` - 创建缺失的数据库表
- `backend/add_sample_characters.py` - 添加示例角色和关系数据
- `backend/test_character_relationships.py` - 测试角色关系可视化

## 注意事项

1. 确保后端服务器正在运行
2. 确保数据库连接正常
3. 如果遇到其他问题，请检查日志文件获取详细错误信息

## 后续改进

1. 添加角色和关系管理界面，方便用户创建和编辑角色及其关系
2. 增强可视化选项，如自定义颜色、布局等
3. 添加更多可视化类型，如角色发展轨迹、情感变化等
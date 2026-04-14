# PDF 合并工具

一个用 Python 写的本地桌面小工具，支持：

- 选择多份本地 PDF
- 每个文件单独填写页码范围，例如 `1-3,5,8-10`
- 上移和下移调整合并顺序
- 选择输出文件夹
- 生成合并后的 PDF

## 环境

- Python 3.9+

## 安装

```bash
python3 -m pip install -r requirements.txt
```

## 运行

```bash
python3 app.py
```

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 页码规则

- 留空表示全部页
- `1-3` 表示第 1 到第 3 页
- `1-3,5,8-10` 表示多个区间
- 页码从 `1` 开始
- 不允许重复页码
- 不允许超出 PDF 总页数

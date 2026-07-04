"""话题相关性过滤器 — 按课程概念域划分话题，同一概念域内的话题视为相关。"""

import re
from typing import List, Dict, Set

# ============================================================
# 概念域定义 — 按课程/知识领域划分，同域内概念互相关联
# ============================================================

CONCEPT_DOMAINS: Dict[str, Set[str]] = {
    # ---------- 数据结构与算法 ----------
    "数据结构": {
        "数组", "链表", "栈", "队列", "树", "二叉树", "二叉搜索树", "平衡树", "AVL树",
        "红黑树", "B树", "B+树", "图", "有向图", "无向图", "哈希表", "哈希", "散列表",
        "堆", "最大堆", "最小堆", "优先队列", "字典", "集合", "跳表", "并查集",
        "遍历", "前序", "中序", "后序", "层序", "深度优先", "广度优先", "DFS", "BFS",
        "递归", "迭代", "分治", "动态规划", "贪心", "回溯", "剪枝", "记忆化搜索",
        "排序", "冒泡", "选择排序", "插入排序", "快排", "归并排序", "堆排序", "计数排序",
        "桶排序", "基数排序", "希尔排序", "二分查找", "线性查找", "搜索",
        "时间复杂度", "空间复杂度", "大O", "最优", "最坏", "平均",
        "指针", "引用", "节点", "边", "度", "叶子", "根", "子树", "路径",
    },
    # ---------- Python 程序设计 ----------
    "Python基础": {
        "Python", "python", "变量", "数据类型", "int", "float", "str", "bool", "list", "tuple",
        "dict", "set", "字符串", "列表", "元组", "字典", "集合", "切片", "索引",
        "条件", "if", "else", "elif", "循环", "for", "while", "break", "continue",
        "函数", "def", "参数", "返回值", "return", "lambda", "匿名函数", "闭包",
        "装饰器", "生成器", "yield", "迭代器", "iter", "推导式", "列表推导",
        "异常", "try", "except", "finally", "raise", "错误处理", "调试",
        "模块", "import", "包", "pip", "虚拟环境", "venv", "conda",
        "文件", "open", "读写", "with", "csv", "json", "pickle", "文件操作",
        "print", "input", "format", "f-string", "格式化",
    },
    "Python面向对象": {
        "类", "对象", "面向对象", "OOP", "继承", "多态", "封装", "抽象",
        "方法", "属性", "self", "__init__", "super", "类方法", "静态方法",
        "私有", "公有", "保护", "接口", "抽象类", "多继承", "MRO", "魔术方法",
        "__str__", "__repr__", "__call__", "__getitem__", "property",
        "设计模式", "单例", "工厂", "观察者", "dataclass",
    },
    "Python常用库": {
        "numpy", "pandas", "matplotlib", "requests", "flask", "django",
        "fastapi", "scrapy", "selenium", "pytest", "unittest", "logging",
        "os", "sys", "re", "正则", "datetime", "time", "random", "math",
        "threading", "multiprocessing", "asyncio", "async", "await", "协程",
        "socket", "requests", "urllib", "http", "爬虫", "数据采集",
    },
    # ---------- 计算机网络 ----------
    "网络基础": {
        "网络", "计算机网络", "互联网", "局域网", "LAN", "广域网", "WAN", "城域网", "MAN",
        "拓扑", "星型", "总线型", "环型", "网状", "带宽", "延迟", "吞吐量", "抖动",
        "OSI", "七层模型", "TCP/IP", "分层", "协议栈", "封装", "解封装",
        "协议", "数据包", "帧", "报文", "段", "比特", "字节", "传输",
    },
    "传输层": {
        "TCP", "UDP", "传输层", "端口", "socket", "套接字", "连接",
        "三次握手", "SYN", "ACK", "FIN", "四次挥手", "可靠传输", "确认", "重传",
        "流量控制", "拥塞控制", "滑动窗口", "慢启动", "拥塞避免", "快重传", "快恢复",
        "校验和", "序号", "确认号", "超时", "RTT", "RTO", "捎带确认",
    },
    "网络层": {
        "IP", "IPv4", "IPv6", "IP地址", "子网", "子网掩码", "CIDR", "路由",
        "路由器", "路由表", "RIP", "OSPF", "BGP", "网关", "NAT", "地址转换",
        "ARP", "ICMP", "ping", "traceroute", "分片", "MTU", "TTL", "DHCP",
    },
    "应用层": {
        "HTTP", "HTTPS", "DNS", "域名", "URL", "URI", "FTP", "SMTP", "POP3", "IMAP",
        "Cookie", "Session", "缓存", "代理", "CDN", "负载均衡", "反向代理",
        "REST", "RESTful", "API", "JSON", "XML", "WebSocket", "SSE", "gRPC",
        "TLS", "SSL", "加密", "证书", "CA", "握手", "对称加密", "非对称加密", "公钥", "私钥",
    },
    # ---------- 编译原理 ----------
    "词法语法分析": {
        "编译", "编译器", "编译原理", "解释器", "翻译", "源程序", "目标程序",
        "词法", "词法分析", "词法分析器", "lex", "flex", "token", "记号", "模式",
        "正则", "正则表达式", "自动机", "DFA", "NFA", "有限自动机", "状态机", "状态转换",
        "文法", "语法", "上下文无关", "产生式", "推导", "归约", "句型", "句子",
        "语法树", "分析树", "抽象语法树", "AST", "语法分析", "语法分析器", "yacc", "bison",
        "LL", "LL1", "LR", "SLR", "LALR", "递归下降", "预测分析", "移进", "归约",
        "二义性", "左递归", "左公因子", "FIRST", "FOLLOW", "预测分析表",
    },
    "语义与代码生成": {
        "语义", "语义分析", "类型检查", "类型系统", "类型推导", "类型转换",
        "符号表", "作用域", "声明", "定义", "标识符", "名字解析",
        "中间代码", "三地址码", "四元式", "三元式", "逆波兰", "后缀表达式",
        "代码生成", "目标代码", "汇编", "寄存器", "寄存器分配", "指令选择",
        "优化", "编译优化", "常量传播", "死代码", "公共子表达式", "循环优化",
        "内联", "代码移动", "强度削弱", "窥孔优化", "DAG", "控制流", "数据流",
    },
    # ---------- 人工神经网络 ----------
    "神经网络基础": {
        "神经网络", "人工神经网络", "ANN", "神经元", "感知机", "多层感知机", "MLP",
        "激活函数", "Sigmoid", "ReLU", "Tanh", "Softmax", "LeakyReLU", "ELU",
        "权重", "偏置", "参数", "前向传播", "反向传播", "BP", "梯度", "梯度下降",
        "SGD", "Adam", "RMSprop", "Momentum", "学习率", "batch", "epoch", "iteration",
        "损失函数", "交叉熵", "均方误差", "MSE", "MAE", "过拟合", "欠拟合",
        "正则化", "L1", "L2", "Dropout", "BatchNorm", "早停", "数据增强",
        "训练", "测试", "验证", "准确率", "召回率", "F1", "混淆矩阵",
    },
    "CNN": {
        "CNN", "卷积", "卷积神经网络", "卷积核", "滤波器", "特征图", "通道",
        "池化", "最大池化", "平均池化", "全连接", "Flatten", "感受野",
        "图像识别", "图像分类", "目标检测", "LeNet", "AlexNet", "VGG", "ResNet",
        "Inception", "残差", "残差连接", "迁移学习", "微调", "fine-tune",
    },
    "RNN与序列模型": {
        "RNN", "循环神经网络", "LSTM", "长短期记忆", "GRU", "门控", "双向RNN",
        "序列", "时序", "时间序列", "梯度消失", "梯度爆炸", "截断", "BPTT",
        "Seq2Seq", "编码器", "解码器", "Encoder", "Decoder", "注意力", "Attention",
        "自注意力", "多头注意力", "Transformer", "BERT", "GPT", "大模型", "LLM",
        "位置编码", "token", "embedding", "词嵌入", "预训练", "提示", "prompt",
        "微调", "fine-tuning", "RLHF", "指令微调", "思维链", "COT",
    },
    # ---------- Linux ----------
    "Linux系统": {
        "Linux", "linux", "Unix", "ubuntu", "centos", "debian", "命令行", "终端", "shell",
        "bash", "zsh", "文件系统", "目录", "根目录", "home", "etc", "var", "tmp",
        "权限", "chmod", "chown", "rwx", "用户", "用户组", "root", "sudo", "su",
        "进程", "ps", "top", "htop", "kill", "后台", "nohup", "&", "fg", "bg",
        "管道", "重定向", "stdin", "stdout", "stderr", "grep", "awk", "sed",
        "环境变量", "PATH", "export", "source", "alias", "配置文件", "bashrc", "profile",
    },
    "Linux文件与软件": {
        "ls", "cd", "pwd", "mkdir", "rm", "cp", "mv", "cat", "less", "more",
        "head", "tail", "find", "locate", "which", "whereis", "file", "stat",
        "tar", "gzip", "bzip2", "zip", "unzip", "压缩", "解压",
        "apt", "yum", "dnf", "dpkg", "rpm", "安装", "卸载", "更新", "软件包",
        "vim", "nano", "emacs", "编辑器", "git", "版本控制", "commit", "branch",
        "ssh", "scp", "rsync", "wget", "curl", "下载", "远程", "服务器",
    },
    # ---------- 数据库 ----------
    "数据库": {
        "数据库", "SQL", "MySQL", "SQLite", "PostgreSQL", "MongoDB", "Redis",
        "表", "字段", "行", "列", "主键", "外键", "索引", "约束", "视图",
        "查询", "SELECT", "INSERT", "UPDATE", "DELETE", "JOIN", "GROUP", "ORDER",
        "事务", "ACID", "提交", "回滚", "锁", "并发", "隔离级别", "ORM",
        "SQLAlchemy", "连接", "连接池", "迁移", "备份", "恢复",
    },
}


def _extract_domains(text: str) -> Set[str]:
    """从文本中提取所属的概念域集合。

    遍历所有概念域的关键词，若文本中包含任一关键词，则该域被匹配。
    """
    matched_domains: Set[str] = set()
    text_lower = text.lower()
    for domain_name, keywords in CONCEPT_DOMAINS.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                matched_domains.add(domain_name)
                break  # 一个关键词命中即认为属于该域
    return matched_domains


def _domain_similarity(domains_a: Set[str], domains_b: Set[str]) -> float:
    """计算两个域集合的 Jaccard 相似度。"""
    if not domains_a or not domains_b:
        return 0.0
    intersection = len(domains_a & domains_b)
    union = len(domains_a | domains_b)
    return intersection / union


def filter_relevant_history(
    history_messages: List[Dict[str, str]],
    current_message: str,
    similarity_threshold: float = 0.0,
    min_keep: int = 3,
) -> List[Dict[str, str]]:
    """从历史对话中筛选与当前话题属于同一概念域的消息。

    策略：
    1. 提取当前消息的概念域
    2. 提取每条历史消息的概念域
    3. 计算域集合的 Jaccard 相似度
    4. 相似度 > 0（至少共享一个域）即视为相关
    5. 最近 min_keep 条消息始终保留

    Args:
        history_messages: 历史对话列表 [{"role": "user/assistant", "content": "..."}]
        current_message: 当前用户输入
        similarity_threshold: 域相似度阈值（默认 0 即共享任意域即为相关）
        min_keep: 最少保留的最近消息数

    Returns:
        筛选后的相关消息列表（保持原始顺序）
    """
    if not history_messages:
        return []

    current_domains = _extract_domains(current_message)

    # 当前消息未匹配到任何概念域，保留全部历史（避免误过滤）
    if not current_domains:
        return history_messages

    scored = []
    for i, msg in enumerate(history_messages):
        msg_domains = _extract_domains(msg.get("content", ""))
        score = _domain_similarity(current_domains, msg_domains)
        scored.append((i, msg, score, msg_domains))

    total = len(scored)
    relevant = []
    for i, msg, score, msg_domains in scored:
        is_recent = (total - i) <= min_keep
        is_relevant = score > similarity_threshold
        if is_recent or is_relevant:
            relevant.append(msg)

    filtered_count = len(history_messages) - len(relevant)
    if filtered_count > 0:
        import logging
        logger = logging.getLogger(__name__)
        logger.info(
            f"话题过滤 [{','.join(sorted(current_domains))}]: "
            f"{len(history_messages)} 条 → 保留 {len(relevant)} 条, 过滤 {filtered_count} 条"
        )

    return relevant
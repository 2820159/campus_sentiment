# -*- coding: utf-8 -*-
"""
情感分析服务
基于词典法的中文情感分析
"""
import jieba
import jieba.analyse
import re

# 正面情感词典
POSITIVE_WORDS = {
    '好', '棒', '赞', '优秀', '喜欢', '感谢', '满意', '开心', '高兴', '快乐',
    '幸福', '美好', '精彩', '出色', '厉害', '不错', '完善', '进步', '提升',
    '改善', '支持', '推荐', '表扬', '鼓励', '认可', '肯定', '赞扬', '欢迎',
    '期待', '希望', '相信', '信任', '放心', '安心', '舒适', '方便', '便利',
    '顺利', '成功', '胜利', '努力', '积极', '主动', '热情', '认真', '负责',
    '细心', '用心', '贴心', '周到', '温馨', '温暖', '友好', '和谐', '团结',
    '丰富', '充实', '美味', '干净', '整洁', '先进', '高效', '专业', '优化',
    '增加', '提高', '解决', '改进', '加强', '完美', '优质', '实惠', '划算',
}

# 负面情感词典
NEGATIVE_WORDS = {
    '差', '糟', '烂', '坏', '难', '贵', '挤', '脏', '乱', '吵',
    '失望', '不满', '投诉', '抱怨', '批评', '问题', '故障', '损坏', '破旧',
    '危险', '安全', '事故', '受伤', '盗窃', '打架', '斗殴', '欺凌', '骚扰',
    '歧视', '不公', '不合理', '违规', '违法', '作弊', '抄袭', '造假', '腐败',
    '浪费', '低效', '混乱', '拥挤', '难受', '痛苦', '焦虑', '压力', '担心',
    '害怕', '恐惧', '愤怒', '生气', '烦恼', '郁闷', '沮丧', '失落', '无奈',
    '抑郁', '心理', '崩溃', '绝望', '厌倦', '疲惫', '恶心', '讨厌', '反感',
    '欺骗', '欺诈', '坑', '黑', '乱收费', '强制', '逼迫', '威胁', '恐吓',
    '停水', '停电', '噪音', '漏水', '发霉', '变质', '过期', '短缺', '涨价',
    '网贷', '赌博', '毒品', '火灾', '地震', '暴力', '歧视', '挂科',
}

# 否定词
NEGATION_WORDS = {'不', '没', '无', '非', '未', '别', '莫', '勿', '毫不', '从不', '绝不'}

# 程度副词（增强）
INTENSIFY_WORDS = {'很', '非常', '十分', '极', '特别', '超级', '相当', '格外', '极其', '尤为'}

# 程度副词（减弱）
WEAKEN_WORDS = {'有点', '稍微', '略微', '较', '比较', '还算', '勉强', '将就'}

# 主题关键词映射
TOPIC_MAP = {
    '校园安全': ['打架', '斗殴', '火灾', '盗窃', '骚扰', '欺凌', '危险', '事故', '违法', '暴力'],
    '教学管理': ['课程', '教学', '老师', '教授', '作业', '考试', '挂科', '学分', '成绩', '辅导员',
                '奖学金', '助学金', '评奖', '抄袭', '作弊', '教务', '图书馆', '实验室'],
    '学生生活': ['食堂', '宿舍', '寝室', '澡堂', '宿管', '水', '电', '网络', 'wifi',
                '快递', '外卖', '超市', '操场', '体育馆', '图书馆', '心理', '社团', '活动'],
    '校园环境': ['环境', '绿化', '卫生', '厕所', '教室', '宿舍楼', '操场', '道路', '停车', '设施'],
    '校园管理': ['规定', '制度', '政策', '管理', '处分', '违规', '门禁', '请假', '手续', '审批'],
}


def clean_text(text):
    """清洗文本"""
    # 去除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    # 去除URL
    text = re.sub(r'http[s]?://\S+', '', text)
    # 去除多余空白
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def analyze_sentiment(text):
    """
    分析文本情感倾向
    返回: (sentiment, score)
    sentiment: 'positive' | 'negative' | 'neutral'
    score: -1.0 ~ 1.0
    """
    if not text:
        return 'neutral', 0.0

    text = clean_text(text)
    words = list(jieba.cut(text))

    pos_count = 0
    neg_count = 0
    total_weight = 0.0

    i = 0
    while i < len(words):
        word = words[i]
        weight = 1.0

        # 检查前面是否有程度副词
        if i > 0:
            prev = words[i - 1]
            if prev in INTENSIFY_WORDS:
                weight = 2.0
            elif prev in WEAKEN_WORDS:
                weight = 0.5

        # 检查前面是否有否定词（往前找2个词）
        negated = False
        for j in range(max(0, i - 2), i):
            if words[j] in NEGATION_WORDS:
                negated = True
                break

        if word in POSITIVE_WORDS:
            if negated:
                neg_count += weight
            else:
                pos_count += weight
            total_weight += weight
        elif word in NEGATIVE_WORDS:
            if negated:
                pos_count += weight * 0.5
            else:
                neg_count += weight
            total_weight += weight

        i += 1

    if total_weight == 0:
        return 'neutral', 0.0

    score = (pos_count - neg_count) / total_weight

    if score > 0.1:
        sentiment = 'positive'
    elif score < -0.1:
        sentiment = 'negative'
    else:
        sentiment = 'neutral'

    return sentiment, round(score, 3)


def extract_keywords(text, topk=8):
    """
    提取文本关键词
    返回关键词列表
    """
    if not text:
        return []
    text = clean_text(text)
    try:
        keywords = jieba.analyse.extract_tags(text, topK=topk, withWeight=False)
        return keywords
    except Exception:
        return []


def classify_topic(text):
    """
    对文本进行主题分类
    返回主题名称
    """
    if not text:
        return '其他'
    words = set(jieba.cut(text))
    max_score = 0
    best_topic = '其他'
    for topic, topic_words in TOPIC_MAP.items():
        score = len(words & set(topic_words))
        if score > max_score:
            max_score = score
            best_topic = topic
    return best_topic


def analyze_post(title, content):
    """
    综合分析一条舆情数据
    返回分析结果字典
    """
    full_text = f"{title} {content}"
    sentiment, score = analyze_sentiment(full_text)
    keywords = extract_keywords(full_text)
    topic = classify_topic(full_text)

    # 判断舆情状态
    if sentiment == 'negative' and score < -0.5:
        status = 'danger'
    elif sentiment == 'negative':
        status = 'warning'
    else:
        status = 'normal'

    return {
        'sentiment': sentiment,
        'sentiment_score': score,
        'keywords': ','.join(keywords),
        'topic': topic,
        'status': status,
    }

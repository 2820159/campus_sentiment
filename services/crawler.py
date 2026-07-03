# -*- coding: utf-8 -*-
"""
数据采集服务
模拟从校园论坛、新闻网等采集舆情数据
"""
import random
from datetime import datetime, timedelta
from services.sentiment import analyze_post

# 模拟数据来源
SOURCES = ['校园BBS', '学校官微', '微信群', '校园论坛', '学生圈', '班级群', '教务系统留言']

# 模拟帖子标题和内容库
MOCK_DATA = [
    # 食堂相关
    {
        'title': '食堂的饭菜价格又涨了，实在吃不起',
        'content': '最近发现学校食堂的饭菜价格又涨价了，一碗普通的米饭配菜要10块钱，对于每个月生活费有限的同学来说真的压力很大。希望学校能控制一下食堂价格，或者增加一些实惠的套餐选择。',
        'source': '校园BBS',
        'author': '匿名同学'
    },
    {
        'title': '今天食堂新出了麻辣香锅，超级好吃！',
        'content': '刚去食堂吃了新推出的麻辣香锅，味道非常棒，食材也很新鲜，价格合理，强烈推荐给大家！希望食堂能一直保持这个水准，多推出一些这样的新菜品。',
        'source': '学生圈',
        'author': '吃货小王'
    },
    {
        'title': '关于食堂卫生问题的投诉',
        'content': '今天在食堂吃饭，发现碗里有一根头发，感觉食堂的卫生管理存在问题。建议学校加强对食堂工作人员的卫生培训，确保食品安全。这不是第一次遇到这种情况了，真的令人失望。',
        'source': '校园论坛',
        'author': '关心卫生的同学'
    },
    # 宿舍相关
    {
        'title': '宿舍突然停水，求问什么时候恢复',
        'content': '今天早上起来发现宿舍停水了，问了一下周围的人说已经停了好几个小时。洗漱都成问题，请问有人知道什么时候能恢复吗？希望学校能提前通知一下，避免给大家带来不便。',
        'source': '微信群',
        'author': '焦急等待的同学'
    },
    {
        'title': '宿舍环境改善了很多，感谢学校！',
        'content': '最近学校对宿舍进行了翻新改造，新换了空调、热水器，寝室环境大幅改善。住宿体验比之前好多了，感谢学校对学生生活的重视和投入，希望继续保持！',
        'source': '学生圈',
        'author': '满意的住校生'
    },
    {
        'title': '宿舍楼道出现鼠患，请学校处理',
        'content': '最近宿舍楼道里出现了老鼠，已经不是第一次见到了。宿舍区域的卫生环境令人担忧，影响同学的正常生活和健康。恳请学校相关部门尽快采取灭鼠措施，保障学生安全。',
        'source': '校园BBS',
        'author': '忧心忡忡的住校生'
    },
    # 教学相关
    {
        'title': '期末考试临近，图书馆座位紧张',
        'content': '现在期末考试快到了，图书馆每天都人满为患，经常找不到座位。建议图书馆能延长开放时间，或者增加座位数量，满足同学们的备考需求。',
        'source': '校园论坛',
        'author': '备考中的同学'
    },
    {
        'title': '某老师教学认真负责，课堂效果很好',
        'content': '张老师的课程讲解清晰，深入浅出，每次课后都会耐心解答同学们的问题。这学期学到了很多实用的知识，感谢张老师的辛勤付出！',
        'source': '学生圈',
        'author': '认真学习的同学'
    },
    {
        'title': '关于奖学金评定标准的疑惑',
        'content': '这次奖学金评定结果出来了，感觉评定标准不够透明。希望学校能公示详细的评分标准和各人的得分情况，让评定过程更公平公正，避免不必要的争议。',
        'source': '校园BBS',
        'author': '关注公平的同学'
    },
    # 校园安全相关
    {
        'title': '校园内发生盗窃事件，请大家注意防范',
        'content': '最近校园内连续发生几起手机和电脑被盗事件，主要集中在图书馆和教学楼。提醒大家注意保管好自己的财物，不要将贵重物品随意放置，离开座位时务必随身携带。',
        'source': '学校官微',
        'author': '安保处'
    },
    {
        'title': '校园夜间照明不足存在安全隐患',
        'content': '学校部分区域（如操场附近、后山小道）夜间照明不足，存在一定的安全隐患。特别是女同学夜间独自行走时会感到不安全。建议学校尽快修缮损坏的路灯，加强夜间安全巡逻。',
        'source': '校园论坛',
        'author': '安全意识强的同学'
    },
    # 心理健康相关
    {
        'title': '学业压力太大，感觉很焦虑',
        'content': '最近课程任务繁重，加上即将到来的期末考试，感觉压力非常大，经常失眠，情绪也很不稳定。不知道有没有同学有同样的感受？希望学校心理中心能提供更多的支持和帮助。',
        'source': '校园BBS',
        'author': '压力山大的同学'
    },
    {
        'title': '学校心理健康活动很有帮助',
        'content': '参加了学校举办的心理健康月系列活动，收获很大。通过心理讲座和团体辅导，学到了很多情绪管理的方法，感觉整个人都轻松了很多。感谢学校关注学生的心理健康！',
        'source': '学生圈',
        'author': '阳光向上的同学'
    },
    # 校园设施相关
    {
        'title': '体育馆设施老化需要更新',
        'content': '学校体育馆的一些健身器材已经老化损坏，存在使用安全隐患。篮球场的地板也出现了翘起的情况。建议学校及时对老化设施进行维修更换，保障学生的运动安全。',
        'source': '校园论坛',
        'author': '爱运动的同学'
    },
    {
        'title': '学校新建的自习室非常棒！',
        'content': '新建的二号教学楼自习室正式开放了，环境安静整洁，座位宽敞舒适，还有充电插座，真的太贴心了！希望学校能多建几个这样的自习空间，解决期末季座位不足的问题。',
        'source': '学生圈',
        'author': '自习达人'
    },
    # 校园活动相关
    {
        'title': '校运动会圆满举行，同学们积极参与',
        'content': '本年度校运动会在体育场顺利举行，各学院同学踊跃参与，现场气氛热烈。运动员们在赛场上奋力拼搏，展现了我校学生积极向上的精神风貌。',
        'source': '学校官微',
        'author': '校团委'
    },
    {
        'title': '关于校园网络质量的建议',
        'content': '最近校园网络速度很慢，尤其是晚上高峰时段，宿舍区网络几乎无法正常使用，严重影响了学生的学习和生活。希望学校能够升级网络基础设施，提升网速和稳定性。',
        'source': '校园BBS',
        'author': '经常掉线的同学'
    },
    {
        'title': '强烈谴责校园内出现欺凌现象',
        'content': '近期有同学反映在校园内遭受言语欺凌和排挤，这种现象令人痛心。校园应该是一个安全、友善的学习环境。恳请学校高度重视此类问题，建立完善的反欺凌机制，保护每位同学的权益。',
        'source': '校园BBS',
        'author': '正义的同学'
    },
    {
        'title': '学生会换届选举顺利完成',
        'content': '本次学生会换届选举过程透明、公正，同学们积极参与投票。新一届学生会成员充满活力，相信他们能够切实代表同学利益，为大家服务。祝新一届学生会工作顺利！',
        'source': '学校官微',
        'author': '学生处'
    },
    {
        'title': '停车管理混乱，严重影响校园通行',
        'content': '校园内电动车随意停放的问题越来越严重，不仅堵塞了通道，影响行人通行，也存在安全隐患。希望学校加强停车管理，划定专门的停车区域，并严格执行相关规定。',
        'source': '校园论坛',
        'author': '关注校园秩序的同学'
    },
]


def generate_mock_posts(count=20):
    """
    生成模拟的校园舆情数据
    """
    results = []
    now = datetime.now()

    # 打乱数据顺序
    data_pool = MOCK_DATA.copy()
    random.shuffle(data_pool)

    for i in range(min(count, len(data_pool))):
        item = data_pool[i].copy()

        # 生成随机发布时间（过去30天内）
        days_ago = random.randint(0, 30)
        hours_ago = random.randint(0, 23)
        publish_time = now - timedelta(days=days_ago, hours=hours_ago)

        # 生成随机互动数据
        likes = random.randint(0, 500)
        comments = random.randint(0, 200)
        shares = random.randint(0, 100)

        # 进行情感分析
        analysis = analyze_post(item['title'], item['content'])

        item.update({
            'publish_time': publish_time,
            'likes': likes,
            'comments': comments,
            'shares': shares,
            **analysis
        })
        results.append(item)

    return results


def crawl_and_save(app, db, Post, Keyword, Alert):
    """
    执行采集并保存到数据库
    """
    with app.app_context():
        posts_data = generate_mock_posts(count=len(MOCK_DATA))
        saved_count = 0

        for data in posts_data:
            # 检查是否重复（按标题去重）
            existing = Post.query.filter_by(title=data['title']).first()
            if existing:
                continue

            post = Post(
                title=data['title'],
                content=data['content'],
                source=data['source'],
                author=data.get('author', '匿名'),
                publish_time=data['publish_time'],
                likes=data['likes'],
                comments=data['comments'],
                shares=data['shares'],
                sentiment=data['sentiment'],
                sentiment_score=data['sentiment_score'],
                topic=data['topic'],
                keywords=data['keywords'],
                status=data['status'],
            )
            db.session.add(post)
            db.session.flush()  # 获取post.id

            # 检查关键词预警
            active_keywords = Keyword.query.filter_by(is_active=True).all()
            full_text = f"{data['title']} {data['content']}"
            for kw in active_keywords:
                if kw.keyword in full_text:
                    alert = Alert(
                        keyword_id=kw.id,
                        post_id=post.id,
                        keyword=kw.keyword,
                        level=kw.level,
                    )
                    db.session.add(alert)
                    kw.hit_count += 1

            saved_count += 1

        db.session.commit()
        return saved_count

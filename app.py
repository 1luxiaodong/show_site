# 导入必需的库
from flask import Flask, jsonify, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import or_
from datetime import datetime

# 1. 创建 Flask 应用
app = Flask(__name__)

# 2. 基础配置（关键！修改密码为你的 MySQL 密码）
app.config['SECRET_KEY'] = 'show_site_2026'  # 用于 Session 加密
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:yueyue200668@localhost:3306/show_site'  # 替换密码
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # 关闭无用警告

# 3. 初始化扩展
db = SQLAlchemy(app)  # 数据库 ORM
CORS(app)  # 允许跨域（前端能调用后端接口）

# 4. 定义数据模型（数据库表结构）
# 4.1 用户表（存储注册/登录信息）
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)  # 唯一ID
    username = db.Column(db.String(50), unique=True, nullable=False)  # 用户名（唯一）
    password_hash = db.Column(db.String(200), nullable=False)  # 加密后的密码

    # 加密密码的方法
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    # 验证密码的方法
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# 4.2 综艺表（存储100个综艺数据）
class Show(db.Model):
    __tablename__ = 'show'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)  # 综艺名称
    cover = db.Column(db.String(500), nullable=False)  # 封面图链接
    official_url = db.Column(db.String(500), nullable=False)  # 正版跳转链接
    type = db.Column(db.String(50))  # 分类（真人秀/音乐等）
    heat = db.Column(db.Integer, default=0)  # 热度
    description = db.Column(db.Text)  # 简介

# 5. 100个综艺数据（直接复制进来，不用单独写脚本）
shows_data = [
    {
        "title": "奔跑吧·茶马古道篇",
        "type": "真人秀",
        "cover": "https://pic7.iqiyipic.com/image/20241124/f4/a8/a_100593098_m_601_m3_592_333.avif",
        "description": "兄弟团重走茶马古道，解锁全新冒险",
        "heat": 9865,
        "official_url": "https://www.iqiyi.com/search/%E5%A5%94%E8%B7%91%E5%90%A7%E8%8C%B6%E9%A9%AC%E5%8F%A4%E9%81%93%E7%AF%87.html"
    },
    {
        "title": "歌手2024",
        "type": "音乐",
        "cover": "https://pic5.iqiyipic.com/image/20240515/96/4b/a_100574026_m_601_m1_284_160.avif",
        "description": "顶级音乐竞技盛宴，华语乐坛神仙打架",
        "heat": 8754,
        "official_url": "https://www.miguvideo.com/p/detail/914100666?channelId=GAAAB000909039500000000&pwId=&pkgId=b&vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=b419aaacb49a1073d5cedff43e29ca4b"
    },
    {
        "title": "王牌对王牌第八季",
        "type": "搞笑",
        "cover": "http://pic1.iqiyipic.com/image/20220311/de/2e/a_100495639_m_601_m6_260_360.jpg",
        "description": "欢乐回归，笑泪交织，王牌家族全员集结",
        "heat": 9520,
        "official_url": "https://www.iqiyi.com/v_p6vblkn4kc.html?s3=pca_115_word_enlarge&s4=0&vfrmblk=pca_115_word_enlarge&vfrm=3&e2=9ff9aa5aeac6be3c08ba3b8580103c93&s2=3&vfrmrst=0"
    },
    {
        "title": "心动的信号第七季",
        "type": "情感",
        "cover": "https://pic0.iqiyipic.com/image/20240902/6c/08/a_100588291_m_601_284_160.avif",
        "description": "素人恋爱社交推理，解锁心动双向奔赴",
        "heat": 9210,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc0020007w2ck0%2Fk41008uttcc.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=35e9aa169c046c3527b2e06daccc0749"
    },
    {
        "title": "国家宝藏第四季",
        "type": "文化",
        "cover": "https://pic7.iqiyipic.com/image/20240527/84/f0/a_100575881_m_601_m2_592_333.avif",
        "description": "文博探索，传承文明，解锁国宝背后的故事",
        "heat": 8900,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NjE1MjMxMTIzOTc4MDEwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D7c39aabe61b2b368f13a2c9811aa3809%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773712313455&tv_id=&sign=457930E8E43886ACD289EF1605FFEBD2"
    },
    {
        "title": "中餐厅第八季",
        "type": "美食",
        "cover": "https://pic0.iqiyipic.com/image/20240716/2a/f2/a_100582255_m_601_284_160.avif",
        "description": "东方味道，丝路飘香，用美食传递中国温度",
        "heat": 8850,
        "official_url": "https://www.mgtv.com/h/663038.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=66f9aaf6d849c6a37e46c0e4c4f53db0"
    },
    {
        "title": "这！就是街舞第六季",
        "type": "竞技",
        "cover": "https://pic9.iqiyipic.com/image/20231106/6f/08/a_100548809_m_601_284_160.avif",
        "description": "Battle For Peace，顶尖舞者巅峰对决",
        "heat": 8760,
        "official_url": "https://v.youku.com/v_show/id_XNjEyMTQ3MDY1Mg==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=bcd9aa91be59761d5b3fd078a044e389"
    },
    {
        "title": "鲁豫有约一日行",
        "type": "访谈",
        "cover": "https://pic2.iqiyipic.com/image/20251014/07/64/a_100690226_m_601_m1_592_333.avif",
        "description": "深度对话大咖，解锁人生百态",
        "heat": 8500,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MzE5NzEzMjI1Njg1MzQwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_number_enlarge%26s4%3D0%26e2%3D3c49aa6d3cb8e48ee58ded3d80f718b2%26vfrm%3D3%26vfrmblk%3Dpca_115_number_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773712700731&tv_id=&sign=C67F722AF148EB7BD271191C35A52A95"
    },
    {
        "title": "爸爸当家第三季",
        "type": "亲子",
        "cover": "https://pic0.iqiyipic.com/image/20240401/3f/20/a_100569874_m_601_284_160.avif",
        "description": "全职爸爸的成长记，萌娃爆笑日常",
        "heat": 8450,
        "official_url": "https://www.mgtv.com/h/636681.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=a7b9aa498918d6761970a7147601b8a7"
    },
    {
        "title": "极限挑战第十季",
        "type": "真人秀",
        "cover": "https://pic8.iqiyipic.com/image/20240705/58/ae/a_100569645_m_601_m20_592_333.avif",
        "description": "一起去发现美好，极限男团全新出发",
        "heat": 8300,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MTkxNjA3MzM5ODA3NDkwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D5da9aacfc9fe1124ffb30942e2050225%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773712979576&tv_id=&sign=FF6C577966C4AF7C552B8B9EBAFF15EF"
    },
    {
        "title": "天赐的声音第五季",
        "type": "音乐",
        "cover": "https://pic6.iqiyipic.com/image/20240711/0e/d2/a_100570113_m_601_m6_592_333.avif",
        "description": "用音乐治愈人心，用歌声传递力量",
        "heat": 9805,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MzMyMDY2NTc5NzM5ODAwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D5269aaf089d76b7cb3778a8727f70406%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773713118549&tv_id=&sign=C7545579B06FD87B01D251910F59D366"
    },
    {
        "title": "一年一度喜剧大赛",
        "type": "搞笑",
        "cover": "https://pic8.iqiyipic.com/image/20251204/21/d8/a_100503229_m_601_m26_592_333.avif",
        "description": "发现更多喜剧新人，解锁爆笑名场面",
        "heat": 8100,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NDUwOTQ3NTU4MzY4ODQwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D81a9aab16b280f694783512ed5f8345d%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773713393321&tv_id=&sign=4656011CED1DC139F3B2A7B035B74282"
    },
    {
        "title": "花儿与少年·丝路季",
        "type": "真人秀",
        "cover": "https://pic3.iqiyipic.com/image/20231030/d1/0f/a_100547930_m_601_m2_284_160.avif",
        "description": "花少团重走丝绸之路，解锁异国治愈之旅",
        "heat": 9380,
        "official_url": "https://www.mgtv.com/h/593651.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=95e9aaad6fcb6bf7704b85d217399139"
    },
    {
        "title": "向往的生活第七季",
        "type": "真人秀",
        "cover": "https://pic0.iqiyipic.com/image/20251224/44/e1/a_100534441_m_601_m1_284_160.avif",
        "description": "蘑菇屋暖心回归，慢下来感受生活本真",
        "heat": 9380,
        "official_url": "https://www.mgtv.com/h/541953.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=3169aadd035f50d18577738b41dff6a4"
    },
    {
        "title": "乘风破浪的姐姐第五季",
        "type": "真人秀",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp001000ac8kcp1726070763/260?imageView2/2/w/235/h/327",
        "description": "30+姐姐无惧年龄，逐梦舞台绽放光芒",
        "heat": 9420,
        "official_url": "https://www.mgtv.com/b/641701/20807924.html?cxid=90fe36tp1"
    },
    {
        "title": "五十公里桃花坞第四季",
        "type": "真人秀",
        "cover": "https://pic1.iqiyipic.com/image/20240527/d6/1e/a_100576035_m_601_284_160.avif",
        "description": "坞民们齐聚海边，解锁群居生活的治愈与欢乐",
        "heat": 9150,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc00200x172sej%2Fy4100ect4g8.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=4229aac2d124c751d560c2524e3cbe7f"
    },
    {
        "title": "乐队的夏天第三季",
        "type": "音乐",
        "cover": "https://pic6.iqiyipic.com/image/20240717/1a/7c/a_100517516_m_601_m18_592_333.avif",
        "description": "集结顶尖乐队，点燃摇滚现场，唱响青春热血",
        "heat": 9050,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MTM4MTAyODc3NzY1ODUwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3Dd4d9aafe04597c9e1a7bb577babb49f1%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773714551032&tv_id=&sign=8D921652806B338291DA9EBB3D3FE583"
    },
    {
        "title": "声生不息·港乐季2",
        "type": "音乐",
        "cover": "https://pic0.iqiyipic.com/image/20251203/d1/31/a_100617139_m_601_m2_592_333.avif",
        "description": "传承港乐经典，续写时代金曲，致敬港乐黄金年代",
        "heat": 8980,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NTcwMzA5ODM2NTA2NzgwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D73f9aa4c27e4d2771d81395c0eafb7c9%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773714636156&tv_id=&sign=2E894D4A1940068CA159E6FD3337BC63"
    },
    {
        "title": "时光音乐会第三季",
        "type": "音乐",
        "cover": "https://pic9.iqiyipic.com/image/20211026/0b/0d/a_100482398_m_601_284_160.avif",
        "description": "歌手齐聚时光庄园，用歌声重温岁月里的经典故事",
        "heat": 8720,
        "official_url": "https://www.mgtv.com/h/577868.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=5819aa50f4edc9d3a91df91884582f97"
    },
    {
        "title": "脱口秀大会第五季",
        "type": "搞笑",
        "cover": "https://pic6.iqiyipic.com/image/20220901/f9/20/a_100516809_m_601_284_160.avif",
        "description": "脱口秀演员齐聚舞台，用幽默解构生活，爆笑名场面不断",
        "heat": 9350,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc0020016b6v6q%2Fs00443gg35a.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=a249aa75d9adc0784bbcf0ee0e48fecb"
    },
    {
        "title": "快乐再出发第二季",
        "type": "搞笑",
        "cover": "https://pic8.iqiyipic.com/image/20221212/af/96/a_100524701_m_601_284_160.avif",
        "description": "0713男团再出发，穷游之旅笑点拉满，治愈又欢乐",
        "heat": 9280,
        "official_url": "https://www.mgtv.com/h/506987.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=d169aaaad46d1805980cb8fef5dff1bf"
    },
    {
        "title": "萌探探探案第三季",
        "type": "搞笑",
        "cover": "https://pic7.iqiyipic.com/image/20230728/b7/28/a_100517502_m_601_m22_592_333.avif",
        "description": "萌探家族解锁经典IP，沉浸式推理，爆笑探案不停歇",
        "heat": 8820,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NDE4OTQxMTQxMDQ1NjYwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D47c9aa963dc3f7834604718cb59aa315%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773715751451&tv_id=&sign=D617BB4DD240268FCE40392C227D6DF6"
    },
    {
        "title": "再见爱人第四季",
        "type": "情感",
        "cover": "https://pic7.iqiyipic.com/image/20241012/43/c9/a_100592637_m_601_284_160.avif",
        "description": "三对婚姻危机夫妻开启治愈之旅，直面婚姻里的爱与痛",
        "heat": 9180,
        "official_url": "https://www.mgtv.com/h/696137.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=5a09aaee8562701097dcb900052e03ef"
    },
    {
        "title": "半熟恋人第三季",
        "type": "情感",
        "cover": "https://pic3.iqiyipic.com/image/20240229/26/c7/a_100566553_m_601_284_160.avif",
        "description": "30+轻熟男女齐聚半熟公寓，解锁成年人的浪漫爱情",
        "heat": 8950,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc00200uvi2882%2Fn0048a8kaem.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=48c9aabab9bef23429af731901b44dea"
    },
    {
        "title": "中国诗词大会第八季",
        "type": "文化",
        "cover": "https://pic0.iqiyipic.com/image/20230629/18/d3/a_100043857_m_601_m4_284_160.avif",
        "description": "赏中华诗词，寻文化基因，品生活之美，传承诗词文化",
        "heat": 8800,
        "official_url": "https://tv.cctv.com/2015/04/23/VIDA1429774772631979.shtml?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=4119aa0f69ee46645dd1a2f1d1a0990b"
    },
    {
        "title": "朗读者第三季",
        "type": "文化",
        "cover": "https://pic4.iqiyipic.com/image/20210817/df/76/a_100472794_m_601_284_160.avif",
        "description": "用文字治愈心灵，用朗读传递力量，聆听背后的人生故事",
        "heat": 8650,
        "official_url": "https://tv.cctv.com/2020/10/21/VIDAp1kohD5aCSTSuoAI22TA201021.shtml?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=d0e9aa5c256c08d365539bde73026eb6"
    },
    {
        "title": "拜托了冰箱第八季",
        "type": "美食",
        "cover": "https://pic5.iqiyipic.com/image/20241230/ef/5a/a_100010856_m_601_m7_592_333.avif",
        "description": "明星冰箱大揭秘，厨师用限定食材解锁创意美食盛宴",
        "heat": 8700,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjAyNTQyNzAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3Df199aa217f9ff99f1afac38c9b285376%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773716154329&tv_id=&sign=949AC7453451FDBE4780C5120D636993"
    },
    {
        "title": "舌尖上的中国·新年特辑",
        "type": "美食",
        "cover": "https://pic1.iqiyipic.com/image/20260213/db/e9/a_100617907_m_601_m6_592_333.avif",
        "description": "走遍中国大江南北，解锁各地新年美食，品味人间烟火",
        "heat": 8680,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MTQ2NTI1NjE5MTY2ODAwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_number_enlarge%26s4%3D0%26e2%3D79e9aa38b218c9862d7aaff7016cc802%26vfrm%3D3%26vfrmblk%3Dpca_115_number_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773793372029&tv_id=&sign=C533C4ACEC46C019E3CCA314B680B1C5"
    },
    {
        "title": "我可以47",
        "type": "竞技",
        "cover": "https://puui.qpic.cn/vcover_vt_pic/0/mzc002008ahj9zk1697864174126/260?imageView2/2/w/235/h/327",
        "description": "47位顶尖体能强者齐聚，极限挑战，解锁人类体能天花板",
        "heat": 8600,
        "official_url": "https://v.qq.com/x/cover/mzc002008ahj9zk/t0047l2030t.html"
    },
    {
        "title": "非常静距离",
        "type": "访谈",
        "cover": "https://pic8.iqiyipic.com/image/20230629/d1/9f/a_50907852_m_601_m28_592_333.avif",
        "description": "深度对话当红艺人，褪去光环，解锁明星最真实的一面",
        "heat": 8350,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MTgwNzg1MjAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D09a9aad769014bd13c9f96ae87952618%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773793585591&tv_id=&sign=FE63F251FD89E4CC8169FA5BF05A346E"
    },
    {
        "title": "爸爸去哪儿·重启季",
        "type": "亲子",
        "cover": "https://pic5.iqiyipic.com/image/20220804/7b/29/a_100000976_m_601_m2_592_333.avif",
        "description": "明星爸爸带娃开启乡村之旅，爆笑成长，解锁暖心亲子时光",
        "heat": 8400,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjAwMDgzMjAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D2089aa1687c309be97841f9a80f5b0ed%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773793627617&tv_id=&sign=9BFD780771AC1D6C147D2F3CD5CCF69C"
    },
    {
        "title": "妈妈是超人第四季",
        "type": "亲子",
        "cover": "https://pic7.iqiyipic.com/image/20260113/ca/20/a_100616263_m_601_m2_592_333.avif",
        "description": "明星妈妈直面育儿挑战，解锁超人妈妈的成长与治愈",
        "heat": 8250,
        "official_url": "https://www.iqiyi.com/search/%E5%A6%88%E5%A6%88%E6%98%AF%E8%B6%85%E4%BA%BA%E7%AC%AC%E5%9B%9B%E5%AD%A3.html"
    },
    {
        "title": "密室大逃脱第六季",
        "type": "真人秀",
        "cover": "https://pic7.iqiyipic.com/image/20240726/a3/3c/a_100583945_m_601_284_160.avif",
        "description": "密逃团解锁高能密室，沉浸式解密，惊险与爆笑并存",
        "heat": 9480,
        "official_url": "https://www.mgtv.com/h/666373.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=65e9aa3b935f1322d41a62ec247606b1"
    },
    {
        "title": "大侦探第九季",
        "type": "真人秀",
        "cover": "https://pic0.iqiyipic.com/image/20240204/ae/4d/a_100564109_m_601_284_160.avif",
        "description": "明星玩家齐聚推理现场，高能烧脑，解锁案件背后的真相",
        "heat": 9380,
        "official_url": "https://www.mgtv.com/h/613741.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=8d79aae84d25f63eb01a4abc585eb3b8"
    },
    {
        "title": "妻子的浪漫旅行第三季",
        "type": "真人秀",
        "cover": "https://pic3.iqiyipic.com/image/20191111/e0/78/a_100363961_m_601_284_160.avif",
        "description": "夫妻携手开启浪漫之旅，解锁婚姻里的甜蜜与成长",
        "heat": 9020,
        "official_url": "https://www.mgtv.com/h/333712.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=b519aa200fcc7229fdf80cd97b5e32d1"
    },
    {
        "title": "哈哈哈哈哈第三季",
        "type": "真人秀",
        "cover": "https://pic8.iqiyipic.com/image/20250313/8f/5f/a_100553862_m_601_m15_592_333.avif",
        "description": "五哈团开启公路旅行，一路爆笑，解锁不同城市的烟火气",
        "heat": 9690,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NzE3NzQ3OTE5MzEzOTEwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D5889aaf5b2a40abdf6e91ec2bb8804d7%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773794465116&tv_id=&sign=E76EFE1E8A2CFD060918668CBCC83D86"
    },
    {
        "title": "青春环游记第五季",
        "type": "真人秀",
        "cover": "https://pic1.iqiyipic.com/image/20240801/05/70/a_100571735_m_601_m16_592_333.avif",
        "description": "春游家族解锁城市文化之旅，爆笑游戏，治愈出行",
        "heat": 8890,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NzA0MzUxNzQ5NjU3MzUwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3Da1f9aaf685fcd42720a81af26b18c7a9%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773794522422&tv_id=&sign=CE1AD2FB577731B1F8B56FF83EDDBEF8"
    },
    {
        "title": "种地吧第二季",
        "type": "真人秀",
        "cover": "https://pic9.iqiyipic.com/image/20251225/e7/15/a_100545219_m_601_m11_592_333.avif",
        "description": "十个勤天回归田间，深耕土地，解锁新农人的成长与热血",
        "heat": 9680,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NjExMzAwNTExMzI0MTEwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D75f9aaeb04fb7068b23f3aa92bd47df6%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773794783758&tv_id=&sign=547B34C4EBD2AD779BCEE6D1F761CDAE"
    },
    {
        "title": "你好星期六",
        "type": "真人秀",
        "cover": "https://pic5.iqiyipic.com/image/20230713/95/f5/a_100491198_m_601_m2_284_160.avif",
        "description": "好6团集结，解锁趣味游戏，爆笑互动，每周六欢乐不停",
        "heat": 9250,
        "official_url": "https://www.mgtv.com/h/822501.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=6589aac099ed8926c73049bedbf5a932"
    },
    {
        "title": "我们的客栈第二季",
        "type": "真人秀",
        "cover": "https://pic3.iqiyipic.com/image/20230628/08/f4/a_100525765_m_601_m16_592_333.avif",
        "description": "明星合伙人经营治愈客栈，重温经典，解锁慢生活的美好",
        "heat": 8780,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=Mjg2MDIyMjYwMDgxNzMwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D9459aafd6491135db0bcce72060dcf4b%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773794912713&tv_id=&sign=AEC1AA0C096F4438158A40F8CA018DC8"
    },
    {
        "title": "追星星的人第三季",
        "type": "真人秀",
        "cover": "https://pic7.iqiyipic.com/image/20230629/30/4b/a_100530604_m_601_m7_592_333.avif",
        "description": "追星团开启星空之旅，奔赴山海，解锁星空下的治愈时光",
        "heat": 8620,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NTY2Mjk5MDA3MjY4MTUwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D0309aa3012266901a85dc4b06dae2370%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773795688124&tv_id=&sign=51BE947760587446051DF9BACAC94ADB"
    },
    {
        "title": "一起露营吧第二季",
        "type": "真人秀",
        "cover": "https://pic3.iqiyipic.com/image/20230426/9c/7b/a_100517524_m_601_m12_592_333.avif",
        "description": "露营家族解锁不同露营地，远离城市喧嚣，体验户外美好",
        "heat": 8580,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NzM4MjgzMzY1MDE1MDEwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D0379aa85d83bd03b910543b49a5efcf9%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773795747311&tv_id=&sign=632959D05419A26F2D089B3891552107"
    },
    {
        "title": "乘风破浪的姐姐第二季",
        "type": "真人秀",
        "cover": "https://2img.hitv.com/preview/sp_images/2021/01/20/20210120202041256.jpg",
        "description": "30+姐姐齐聚舞台，突破自我，逐梦唱跳舞台",
        "heat": 9120,
        "official_url": "https://www.mgtv.com/h/354045.html?fpa=se&lastp=so_result"
    },
    {
        "title": "无限超越班第二季",
        "type": "真人秀",
        "cover": "https://pic2.iqiyipic.com/image/20240229/07/eb/a_100566552_m_601_284_160.avif",
        "description": "艺人齐聚演员训练营，致敬港片经典，打磨演技",
        "heat": 8920,
        "official_url": "https://v.youku.com/v_show/id_XNjM3NzQwNDAyOA==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=4b79aa454b013d8f594e76985619b98a"
    },
    {
        "title": "奔跑吧第九季",
        "type": "真人秀",
        "cover": "https://pic2.iqiyipic.com/image/20250501/6d/d3/a_100611946_m_601_m7_592_333.avif",
        "description": "兄弟团走进乡村，解锁共同富裕成果，传递正能量",
        "heat": 9080,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NTMwOTIzNDkzMzg0NzcwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D6839aad02859f0af68370fbca91b8355%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773795978176&tv_id=&sign=69A83116C7001C8B98FF59AD6DA36355"
    },
    {
        "title": "极限挑战·宝藏行",
        "type": "真人秀",
        "cover": "http://pic2.iqiyipic.com/image/20230628/9c/2a/a_100518472_m_601_m13_260_360.jpg",
        "description": "极限男团走进大美中国，解锁自然风光与人文故事",
        "heat": 8480,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NTU5ODgxNjgwNDg2NTMwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_series_card%26s4%3D0%26e2%3Dabf9aa9bb9320c62f62688af7d148dbf%26vfrm%3D3%26vfrmblk%3Dpca_115_series_card%26vfrmrst%3D0&on_record=1&timestamp=1773796027535&tv_id=&sign=2DC942F7962B8AE0BA0DC66DB23E24AA"
    },
    {
        "title": "女子推理社第二季",
        "type": "真人秀",
        "cover": "https://pic9.iqiyipic.com/image/20241122/17/2f/a_100596800_m_601_284_160.avif",
        "description": "全女班推理团解锁沉浸式案件，高能解密，温暖治愈",
        "heat": 8880,
        "official_url": "https://www.mgtv.com/h/696104.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=2939aa383de605a98d0087abf5dcfe7e"
    },
    {
        "title": "快乐大本营·重启版",
        "type": "真人秀",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp001cqvvl6jqz1726226524/260?imageView2/2/w/235/h/327",
        "description": "经典综艺回归，明星齐聚，爆笑游戏，欢乐不停歇",
        "heat": 9220,
        "official_url": "https://www.mgtv.com/b/349986/12155768.html?cxid=90fe36tp1"
    },
    {
        "title": "向往的生活第八季",
        "type": "真人秀",
        "cover": "https://pic3.iqiyipic.com/image/20250929/15/41/a_100685351_m_601_284_160.avif",
        "description": "老嘉宾回归蘑菇屋，重温经典，解锁慢生活的温暖",
        "heat": 8750,
        "official_url": "https://www.mgtv.com/h/790878.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=7109aa9a97dfc6b561d27ec7d77855ba"
    },
    {
        "title": "花儿与少年·老友季",
        "type": "真人秀",
        "cover": "https://pic5.iqiyipic.com/image/20220729/e5/09/a_100508719_m_601_m1_284_160.avif",
        "description": "经典花少团重聚，开启全新旅行，解锁回忆与新故事",
        "heat": 8690,
        "official_url": "https://www.mgtv.com/h/448096.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=8f69aa1502d20b30305b62c551925608"
    },
    {
        "title": "嗨放派第四季",
        "type": "真人秀",
        "cover": "https://pic5.iqiyipic.com/image/20251022/1e/4e/a_100694881_m_601_592_333.avif",
        "description": "嗨放团解锁奇趣科学实验，用脑洞打破常规，爆笑不停",
        "heat": 8550,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NTIzNjIzNzg0MTcwODQwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3Da339aa2ef832de8d6dc70046dcc1975a%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773796418293&tv_id=&sign=83212142FC97B1D7059BEFAAF6EAB6F9"
    },
    {
        "title": "中国好声音2024",
        "type": "音乐",
        "cover": "https://pic3.iqiyipic.com/image/20260309/cf/ea/a_100118592_m_601_m29_592_333.avif",
        "description": "四大导师集结，挖掘华语乐坛新声，唱响梦想舞台",
        "heat": 9100,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjIwMzI3MjAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D9f29aa2d14d8ba6a1ae866d22bbdf028%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797426870&tv_id=&sign=EEA5E5D786805E77141A45D4F2D0CC2F"
    },
    {
        "title": "我们的歌第六季",
        "type": "音乐",
        "cover": "https://pic6.iqiyipic.com/image/20240722/16/82/a_100581870_m_601_m3_592_333.avif",
        "description": "新老歌手跨界合作，改编经典金曲，解锁音乐新可能",
        "heat": 8960,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NTg0MzQ3NzM4ODQxNDcwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3Dfdb9aa55ee0e59f5b057b8cf6964ccaf%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797467476&tv_id=&sign=EE0CC45971886D16284C718E68B9FFC8"
    },
    {
        "title": "声生不息·家年华季",
        "type": "音乐",
        "cover": "https://pic3.iqiyipic.com/image/20230207/4f/dc/a_100528395_m_601_m1_284_160.avif",
        "description": "集结华语乐坛老中青三代歌手，传唱时代金曲",
        "heat": 9040,
        "official_url": "https://www.mgtv.com/h/528466.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=77a9aa38ad7f592af8168123fce636f9"
    },
    {
        "title": "经典咏流传第七季",
        "type": "音乐",
        "cover": "https://pic0.iqiyipic.com/image/20230629/6f/4c/a_100494114_m_601_m4_592_333.avif",
        "description": "和诗以歌，将经典诗词谱成旋律，传承中华传统文化",
        "heat": 8740,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NjY1MzY2NDg5NDU5MDIwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D2ad9aa03fda8cef51c00d972a413af73%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797554040&tv_id=&sign=1CED6606D352224E75A23CE6A457FF0A"
    },
    {
        "title": "闪光的乐队第二季",
        "type": "音乐",
        "cover": "https://pic8.iqiyipic.com/image/20230629/b2/cd/a_100489312_m_601_m1_592_333.avif",
        "description": "音乐人跨界组队，组建闪光乐队，解锁乐队舞台新魅力",
        "heat": 8660,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=Nzk5NzI5MjY4OTQ4NzgwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D29a9aa9186581b254ad20477e838b468%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797590042&tv_id=&sign=AE0156A9BA2D3364BC3E85BBBE228792"
    },
    {
        "title": "蒙面唱将猜猜猜第五季",
        "type": "音乐",
        "cover": "https://pic9.iqiyipic.com/image/20220815/f1/02/a_100434409_m_601_m1_284_160.avif",
        "description": "歌手蒙面献唱，猜评团解锁歌手身份，悬念与歌声并存",
        "heat": 8590,
        "official_url": "https://v.youku.com/v_show/id_XNDkyMjYyMjk2MA==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=34c9aafedd22b2f2a047ebe65daf70da"
    },
    {
        "title": "我是唱作人第四季",
        "type": "音乐",
        "cover": "https://pic0.iqiyipic.com/image/20230629/c0/b6/a_100357031_m_601_m13_592_333.avif",
        "description": "原创音乐人齐聚，用原创作品对话，解锁华语原创力量",
        "heat": 8520,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjQ3NzMzNTAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3Dc679aaae78f055bae131ff6a22cb0ca1%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797681326&tv_id=&sign=4F4099D49A13667B30C14707FC3FAF56"
    },
    {
        "title": "金曲捞第二季",
        "type": "音乐",
        "cover": "https://pic7.iqiyipic.com/image/20200916/ce/71/a_100042145_m_601_m8_284_160.avif",
        "description": "打捞华语乐坛被遗忘的金曲，重新改编演绎，唤醒经典",
        "heat": 8420,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fjp2qtapvu61be93.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=cef9aab6c354ba29453bbd6248fbe627"
    },
    {
        "title": "说唱新世代第二季",
        "type": "音乐",
        "cover": "https://pic8.iqiyipic.com/image/20250606/30/da/a_100590678_m_601_m10_592_333.avif",
        "description": "集结新生代说唱歌手，用说唱表达态度，传递青年声音",
        "heat": 8860,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjY1NzI3NDY0MTM1MDUwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D5f39aa4f54fbdf18638fb8b67e33f14f%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797755040&tv_id=&sign=E702736F402C652A0D1A41F88478A57F"
    },
    {
        "title": "中国新说唱2024",
        "type": "音乐",
        "cover": "https://pic9.iqiyipic.com/image/20240627/a9/00/a_100540591_m_601_m19_592_333.avif",
        "description": "四大厂牌集结，顶尖rapper同台battle，点燃说唱舞台",
        "heat": 8790,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NDAxNjE0MzU4NzM1MjkwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D5f39aa4f54fbdf18638fb8b67e33f14f%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773797755043&tv_id=&sign=E304480A87B37C82D7F7056F12D04DE7"
    },
    {
        "title": "奇葩说第七季",
        "type": "搞笑",
        "cover": "https://pic0.iqiyipic.com/image/20260115/09/c2/a_100405996_m_601_m7_592_333.avif",
        "description": "奇葩辩手齐聚，针对热点话题展开辩论，金句频出爆笑不断",
        "heat": 9060,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjUyNjg1MzAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D0419aacab5c5c2e9098b754d2d8573f3%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773798466309&tv_id=&sign=E1F0E7A724A0ACBF397AC43F8F0E8FF3"
    },
    {
        "title": "火星情报局第七季",
        "type": "搞笑",
        "cover": "https://pic4.iqiyipic.com/image/20250205/ee/5c/a_100606007_m_601_284_160.avif",
        "description": "特工们齐聚，解锁爆笑脑洞提案，分享有趣的生活发现",
        "heat": 8940,
        "official_url": "https://v.youku.com/v_show/id_XNjQ0NTg0MzU4OA==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=6329aaa55e058612f64c2be0fbbd9dcb"
    },
    {
        "title": "欢乐喜剧人第七季",
        "type": "搞笑",
        "cover": "https://pic4.iqiyipic.com/image/20230828/5c/ea/a_100012099_m_601_m5_592_333.avif",
        "description": "喜剧人齐聚舞台，带来爆笑小品，角逐喜剧之王",
        "heat": 8840,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=Mzc0NTgxMzY5NjY3NzMwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_related_card%26s4%3D0%26e2%3D1569aadc117e69ed1d56b69ca94a56eb%26vfrm%3D3%26vfrmblk%3Dpca_115_related_card%26vfrmrst%3D0&on_record=1&timestamp=1773798536219&tv_id=&sign=B0BF1CED72C8732063C6494315DFCEE3"
    },
    {
        "title": "周六夜现场中国版",
        "type": "搞笑",
        "cover": "https://pic3.iqiyipic.com/image/20180613/56/6c/a_100154211_m_601_m1_284_160.avif",
        "description": "明星嘉宾携手喜剧演员，带来爆笑sketch，解锁全新笑点",
        "heat": 8640,
        "official_url": "https://v.youku.com/v_show/id_XMzY3MzgwNjQ1Ng==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=1339aa163cc2970b4aca044bacdee69f"
    },
    {
        "title": "咱们穿越吧",
        "type": "搞笑",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp001oqm2wxasv1754522099/260?imageView2/2/w/235/h/327",
        "description": "嘉宾穿越回古代，沉浸式体验历史，爆笑解锁历史知识",
        "heat": 8540,
        "official_url": "https://v.qq.com/x/search/?q=%E5%92%B1%E4%BB%AC%E7%A9%BF%E8%B6%8A%E5%90%A7"
    },
    {
        "title": "德云斗笑社第二季",
        "type": "搞笑",
        "cover": "https://pic6.iqiyipic.com/image/20210823/47/33/a_100473689_m_601_284_160.avif",
        "description": "德云社男团齐聚，解锁爆笑相声与游戏，欢乐不停歇",
        "heat": 9190,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc002005cro784%2Fa0040ds7w44.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=efb9aa078b434a8e34879edc6ef7ae28"
    },
    {
        "title": "象牙山爱逗团",
        "type": "搞笑",
        "cover": "https://pic3.iqiyipic.com/image/20210615/75/4e/a_100463706_m_601_284_160.avif",
        "description": "东北喜剧人齐聚，开启城市爆笑之旅，解锁东北式幽默",
        "heat": 8490,
        "official_url": "https://v.youku.com/v_show/id_XNTE2NDM5ODE0OA==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=47b9aa7e55af6bb0e97b0c05727b1e10"
    },
    {
        "title": "喜剧班的春天第三季",
        "type": "搞笑",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp0015rkck6ijt1754512598/260?imageView2/2/w/235/h/327",
        "description": "新生代喜剧人齐聚，带来爆笑小品，解锁喜剧新力量",
        "heat": 8390,
        "official_url": "https://v.qq.com/x/search/?q=%E5%96%9C%E5%89%A7%E7%8F%AD%E7%9A%84%E6%98%A5%E5%A4%A9"
    },
    {
        "title": "宇宙闪烁请注意",
        "type": "搞笑",
        "cover": "http://pic0.iqiyipic.com/image/20251227/58/54/a_100684636_m_601_m5_260_360.jpg",
        "description": "经典综艺回归，解锁各行各业的趣味知识，爆笑与科普并存",
        "heat": 8770,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MTc1OTY1MTA1Nzc3NTAwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_prism_card%26s4%3D0%26e2%3D5759aa18ee1b083ab6ddf78461e6fd7f%26vfrm%3D3%26vfrmblk%3Dpca_115_prism_card%26vfrmrst%3D0&on_record=1&timestamp=1773798862081&tv_id=&sign=5A1E67630F2FE746A68BA835E165A5A7"
    },
    {
        "title": "非日常派对第二季",
        "type": "搞笑",
        "cover": "https://pic0.iqiyipic.com/image/20230629/e2/4d/a_100414547_m_601_m26_592_333.avif",
        "description": "明星嘉宾齐聚派对，解锁爆笑游戏，开启非日常的欢乐",
        "heat": 8320,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjUzMzkzNjAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D4919aa01f769a74586c0b7b1ef44ef7e%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773798911130&tv_id=&sign=B012FA1CABC2768C851000EC320B63D5"
    },
    {
        "title": "喜欢你我也是第五季",
        "type": "情感",
        "cover": "https://pic3.iqiyipic.com/image/20241023/c6/26/a_100545264_m_601_m19_592_333.avif",
        "description": "素人男女齐聚喜欢你小屋，解锁都市男女的恋爱故事",
        "heat": 8870,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=NDQ3NTc4NDYxODA4NTMwMQ%3D%3D&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_word_enlarge%26s4%3D0%26e2%3D14b9aa94889658e1b19d27e828403a7d%26vfrm%3D3%26vfrmblk%3Dpca_115_word_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773798994059&tv_id=&sign=FADE833155C047B73E4300CDC4055D81"
    },
    {
        "title": "恋梦空间第四季",
        "type": "情感",
        "cover": "https://pic8.iqiyipic.com/image/20190111/68/01/a_100238026_m_601_m1_284_160.avif",
        "description": "素人男女开启恋梦之旅，在相处中解锁心动与爱情",
        "heat": 8470,
        "official_url": "https://www.mgtv.com/h/327509.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=94b9aa5932683d4d0d7d6f478743c599"
    },
    {
        "title": "女儿们的恋爱",
        "type": "情感",
        "cover": "https://pic9.iqiyipic.com/image/20190123/c6/5d/a_100244565_m_601_m2_284_160.avif",
        "description": "明星女儿开启恋爱之旅，爸爸们在演播室见证女儿的成长",
        "heat": 8670,
        "official_url": "https://www.mgtv.com/h/328103.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=6989aaeda6cb4d172780390530fc5542"
    },
    {
        "title": "婚前21天",
        "type": "情感",
        "cover": "https://pic1.iqiyipic.com/image/20200306/8d/90/a_100391113_m_601_284_160.avif",
        "description": "备婚情侣在21天里筹备婚礼，解锁婚姻前的甜蜜与考验",
        "heat": 8370,
        "official_url": "https://www.mgtv.com/h/336727.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=52b9aa0f8b9e1716b26fe8148a35ecd7"
    },
    {
        "title": "妻子的选择",
        "type": "情感",
        "cover": "https://pic3.iqiyipic.com/image/20220704/cb/89/a_100508085_m_601_m1_284_160.avif",
        "description": "女性在婚姻中自我成长，解锁婚姻里的选择与救赎",
        "heat": 8270,
        "official_url": "https://www.miguvideo.com/mgs/website/prd/detail.html?cid=734388876&vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=d059aa03365a59b18145f4868b5f7c20"
    },
    {
        "title": "春日迟迟再出发",
        "type": "情感",
        "cover": "https://pic3.iqiyipic.com/image/20220221/39/8f/a_100496481_m_601_284_160.avif",
        "description": "离异男女开启治愈之旅，在相处中重新拥抱爱情",
        "heat": 8570,
        "official_url": "https://www.mgtv.com/h/425461.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=2179aac16e34f3c5c841ca7c72fb9c3b"
    },
    {
        "title": "没谈过恋爱的我第二季",
        "type": "情感",
        "cover": "https://pic8.iqiyipic.com/image/20220307/e4/d9/a_100498013_m_601_284_160.avif",
        "description": "母胎单身的男女齐聚，解锁人生第一次心动与恋爱",
        "heat": 8440,
        "official_url": "https://v.youku.com/v_show/id_XNTIwNTE4ODgzNg==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=1319aa91c5bc4338a573db4ce3d67a46"
    },
    {
        "title": "典籍里的中国",
        "type": "文化",
        "cover": "https://pic8.iqiyipic.com/image/20230628/86/44/a_100447248_m_601_m3_284_160.avif",
        "description": "沉浸式演绎经典典籍，解锁中华典籍背后的故事与精神",
        "heat": 8930,
        "official_url": "https://tv.cctv.com/lm/djldzg/index.shtml?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=2a09aae842746af99c3dfc9bcc423ca7"
    },
    {
        "title": "如果国宝会说话第四季",
        "type": "文化",
        "cover": "https://pic2.iqiyipic.com/image/20221230/a2/72/a_100525913_m_601_m2_284_160.avif",
        "description": "用简短的讲述，解锁国宝背后的历史，传承中华文脉",
        "heat": 8730,
        "official_url": "https://www.miguvideo.com/mgs/website/prd/detail.html?cid=759592951&vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=b819aad6f3652ac1697e5c53cd26dba2"
    },
    {
        "title": "上新了·故宫第五季",
        "type": "文化",
        "cover": "https://pic8.iqiyipic.com/image/20230705/24/e4/a_100219054_m_601_m13_592_333.avif",
        "description": "嘉宾走进故宫，解锁故宫未开放区域，挖掘故宫的历史文化",
        "heat": 8630,
        "official_url": "https://www.iqiyi.com/tvg/to_page_url?album_id=MjMzOTQyMDAx&app_version=17.032.24766&ext_params=s2%3D3%26s3%3Dpca_115_number_enlarge%26s4%3D0%26e2%3D6cb9aa24b6adac80435193259333a49d%26vfrm%3D3%26vfrmblk%3Dpca_115_number_enlarge%26vfrmrst%3D0&on_record=1&timestamp=1773799407946&tv_id=&sign=BC2AF72CAFE85D29E5628A3895B0CDAB://v.qq.com/"
    },
    {
        "title": "非遗里的中国第三季",
        "type": "文化",
        "cover": "https://pic9.iqiyipic.com/image/20250423/b1/09/a_100616803_m_601_284_160.avif",
        "description": "走遍中国各地，解锁非遗技艺，传承中华非物质文化遗产",
        "heat": 8530,
        "official_url": "https://tv.cctv.com/2024/12/21/VIDANrMueOndmiCL9epKBp29241221.shtml?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=67e9aa60b12203da91f8dd5da3c6c639"
    },
    {
        "title": "国家地理·中国篇",
        "type": "文化",
        "cover": "https://pic0.iqiyipic.com/image/20180207/bb/06/a_100081116_m_601_m2_284_160.avif",
        "description": "走遍中国大好河山，解锁自然风光与人文历史，感受中国之美",
        "heat": 8430,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2F85bcx8zbeetsldd%2Fe0020kcszb1.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=fe29aab9be80dc2d4ff5b4d3ace23141"
    },
    {
        "title": "风味人间第三季",
        "type": "美食",
        "cover": "https://pic8.iqiyipic.com/image/20210813/00/18/a_100472156_m_601_284_160.avif",
        "description": "走遍全球，解锁不同地域的美食，探寻美食背后的人文故事",
        "heat": 8910,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc002000li3fi0%2Fh004146chft.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=7559aaa103add63bbf10e0907dbca7be"
    },
    {
        "title": "早餐中国第三季",
        "type": "美食",
        "cover": "https://pic0.iqiyipic.com/image/20210204/1e/00/a_100446676_m_601_284_160.avif",
        "description": "走遍中国各地，解锁不同城市的早餐，品味清晨的人间烟火",
        "heat": 8710,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc00200tl7lt67%2Fw0034lei0e2.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=0849aaac00a3112fd3f492b1c07094ff"
    },
    {
        "title": "向往的生活第六季",
        "type": "美食",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp001000aamwba1726068821/260?imageView2/2/w/236",
        "description": "明星经营治愈食堂，用美食治愈人心，解锁美食背后的故事",
        "heat": 8610,
        "official_url": "https://www.mgtv.com/b/436655/16030480.html?cxid=90fe36tp1"
    },
    {
        "title": "美食告白记",
        "type": "美食",
        "cover": "https://pic5.iqiyipic.com/image/20180209/4a/ec/a_100104410_m_601_m2_284_160.avif",
        "description": "明星亲手制作美食，向重要的人告白，用美食传递情感",
        "heat": 8510,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fh7f23wmibuub68m.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=f719aa62543eb0caf531c91168144f10"
    },
    {
        "title": "人生一串第四季",
        "type": "美食",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp001000ab3alw1767145507/260?imageView2/2/w/235/h/327",
        "description": "走遍中国烧烤摊，解锁各地特色烧烤，品味深夜的人间烟火",
        "heat": 8810,
        "official_url": "https://v.qq.com/x/search/?q=%E4%BA%BA%E7%94%9F%E4%B8%80%E4%B8%B2%E7%AC%AC%E5%9B%9B%E5%AD%A3"
    },
    {
        "title": "乘风破浪的姐姐第四季",
        "type": "竞技",
        "cover": "https://pic7.iqiyipic.com/image/20230516/b8/05/a_100534671_m_601_m1_284_160.avif",
        "description": "姐姐们开启体能竞技挑战，突破自我，解锁女性力量",
        "heat": 8830,
        "official_url": "https://www.mgtv.com/h/641701.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=3679aa17381238cee2b50baaa63c02af"
    },
    {
        "title": "超新星运动会第五季",
        "type": "竞技",
        "cover": "https://pic5.iqiyipic.com/image/20240814/df/da/a_100586281_m_601_284_160.avif",
        "description": "艺人齐聚体育赛场，解锁各项体育竞技，挥洒青春热血",
        "heat": 8730,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc00200lyahj8y%2Fl4100gatysj.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=40c9aa86bf09615614e9621df5b8d935"
    },
    {
        "title": "这！就是灌篮第五季",
        "type": "竞技",
        "cover": "https://pic3.iqiyipic.com/image/20230913/60/7f/a_100544654_m_601_284_160.avif",
        "description": "顶尖篮球爱好者齐聚，热血battle，解锁篮球赛场的激情",
        "heat": 8630,
        "official_url": "https://v.youku.com/v_show/id_XNTk4ODQ0MDYxNg==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=39f9aaa9f200d2919ba95ca771508276"
    },
    {
        "title": "拳力以赴的我们",
        "type": "竞技",
        "cover": "https://pic1.iqiyipic.com/image/20210926/37/dc/a_100478478_m_601_284_160.avif",
        "description": "艺人开启拳击训练与对决，在拳台上突破自我，挥洒热血",
        "heat": 8430,
        "official_url": "https://v.youku.com/v_show/id_XNTE5NzgyMjkyOA==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=2a99aa417ff1f5ee8efdf47dea5dccaf"
    },
    {
        "title": "杨澜访谈录",
        "type": "访谈",
        "cover": "https://pic5.iqiyipic.com/image/20170907/28/33/a_100093664_m_601_m1_284_160.avif",
        "description": "深度对话时代人物，解锁不同领域大咖的人生故事与智慧",
        "heat": 8460,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fcover%2Fy%2Fyvhil1v6txxm0vk.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=e2b9aa1e0a12f165cbd9845b95b44432"
    },
    {
        "title": "可凡倾听",
        "type": "访谈",
        "cover": "https://pic8.iqiyipic.com/image/20220822/a9/7a/a_50907786_m_601_m7_284_160.avif",
        "description": "深度对话文艺界大咖，聆听背后的人生故事与艺术追求",
        "heat": 8360,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc00200b1tptyp.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=5259aa1d15631c08c1141ac5b21d8f3b"
    },
    {
        "title": "十三邀第八季",
        "type": "访谈",
        "cover": "https://pic5.iqiyipic.com/image/20250807/e0/b7/a_100663001_m_601_284_160.avif",
        "description": "许知远对话时代人物，用理性的视角，解锁不同的人生与思想",
        "heat": 8660,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fmzc00200382r10m%2Ff4100tgq2yi.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=2839aa01a27ea45f05e0d26c2d418380"
    },
    {
        "title": "圆桌派第六季",
        "type": "访谈",
        "cover": "https://pic7.iqiyipic.com/image/20231218/bf/d8/a_100554415_m_601_284_160.avif",
        "description": "窦文涛与嘉宾围坐圆桌，针对热点话题畅所欲言，金句频出",
        "heat": 8560,
        "official_url": "https://v.youku.com/v_show/id_XNjIyNjE2NTY5Mg==.html?vfrm=3&vfrmblk=pca_115_site_enlarge&vfrmrst=0&e2=34c9aa0d2e7871ed3c60fde4a2af2373"
    },
    {
        "title": "想想办法吧！爸爸第二季",
        "type": "亲子",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp001m2ccyptsk1754520812/260?imageView2/2/w/235/h/327",
        "description": "爸爸独自带娃开启旅行，在爆笑日常中解锁亲子成长",
        "heat": 8380,
        "official_url": "https://v.qq.com/x/search/?q=%E6%83%B3%E6%83%B3%E5%8A%9E%E6%B3%95%E5%90%A7%EF%BC%81%E7%88%B8%E7%88%B8"
    },
    {
        "title": "超人回来了",
        "type": "亲子",
        "cover": "https://vcover-vt-pic.puui.qpic.cn/vcover_vt_pic/0/sdp00134p5ck9o21754511262/260?imageView2/2/w/235/h/327",
        "description": "记录明星宝宝的日常成长，解锁萌娃的爆笑与暖心瞬间",
        "heat": 8280,
        "official_url": "https://v.qq.com/x/search/?q=%E8%B6%85%E4%BA%BA%E5%9B%9E%E6%9D%A5%E4%BA%86"
    },
    {
        "title": "二胎时代",
        "type": "亲子",
        "cover": "https://pic6.iqiyipic.com/image/20200924/52/da/a_100019551_m_601_m4_284_160.avif",
        "description": "记录二胎家庭的日常，解锁兄弟姐妹之间的暖心与爆笑故事",
        "heat": 8180,
        "official_url": "https://www.iqiyi.com/common/redirect.html?vfrmrst=0&url=https%3A%2F%2Fv.qq.com%2Fx%2Fcover%2Fl35obs6smitqaun.html&vfrm=3&vfrmblk=pca_115_site_enlarge&e2=1d39aa0d4754f6c3726831c8fd647d33"
    },
    {
        "title": "最美的时光",
        "type": "亲子",
        "cover": "https://pic5.iqiyipic.com/image/20210914/78/6a/a_100221256_m_601_m7_284_160.avif",
        "description": "明星与父母开启亲子旅行，在相处中解锁亲情的温暖与成长",
        "heat": 8080,
        "official_url": "https://v.qq.com/"
    }
]

# 6. 初始化数据库+导入综艺数据（一键执行）
@app.route('/api/init', methods=['GET'])
def init_db():
    with app.app_context():
        # 创建所有表（user 和 show 表）
        db.create_all()
        # 清空综艺表旧数据（避免重复导入）
        Show.query.delete()
        # 导入100条综艺数据
        for item in shows_data:
            show = Show(
                title=item['title'],
                cover=item['cover'],
                official_url=item['official_url'],
                type=item['type'],
                heat=item['heat'],
                description=item['description']
            )
            db.session.add(show)
        db.session.commit()
    return jsonify({"code": 200, "msg": "数据库初始化成功！表已创建，100条综艺数据已导入"})

# 7. 核心接口（注册/登录/综艺列表/搜索）
# 7.1 用户注册
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()  # 接收前端传的用户名和密码
    # 检查用户名是否已存在
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'code': 400, 'msg': '用户名已被占用'})
    # 创建新用户（密码加密存储）
    new_user = User(username=data['username'])
    new_user.set_password(data['password'])
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'code': 200, 'msg': '注册成功'})

# 7.2 用户登录
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    # 查找用户
    user = User.query.filter_by(username=data['username']).first()
    # 验证密码
    if user and user.check_password(data['password']):
        # 登录成功，记录Session
        session['user_id'] = user.id
        session['username'] = user.username
        return jsonify({'code': 200, 'msg': '登录成功', 'data': {'username': user.username}})
    return jsonify({'code': 401, 'msg': '用户名或密码错误'})

# 7.3 退出登录
@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()  # 清空Session
    return jsonify({'code': 200, 'msg': '退出成功'})

# 7.4 获取综艺列表（支持分页、分类筛选）
@app.route('/api/shows', methods=['GET'])
def get_shows():
    page = request.args.get('page', 1, type=int)  # 页码，默认第1页
    per_page = request.args.get('per_page', 20, type=int)  # 每页条数，默认20条
    type_filter = request.args.get('type')  # 分类筛选（如“真人秀”）

    query = Show.query
    if type_filter:
        query = query.filter_by(type=type_filter)  # 按分类过滤

    # 分页查询
    pagination = query.order_by(Show.heat.desc()).paginate(page=page, per_page=per_page)
    # 整理返回数据
    result = [{
        'id': s.id, 'title': s.title, 'cover': s.cover,
        'type': s.type, 'description': s.description,
        'heat': s.heat, 'official_url': s.official_url
    } for s in pagination.items]

    return jsonify({
        'code': 200,
        'data': result,
        'total': pagination.total,  # 总条数
        'pages': pagination.pages   # 总页数
    })

# 7.5 搜索综艺（支持标题/分类/简介模糊搜索）
@app.route('/api/search', methods=['GET'])
def search_shows():
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return jsonify({'code': 400, 'msg': '请输入搜索关键词'})

    # 模糊搜索（标题、分类、简介包含关键词）
    results = Show.query.filter(
        or_(
            Show.title.like(f'%{keyword}%'),
            Show.type.like(f'%{keyword}%'),
            Show.description.like(f'%{keyword}%')
        )
    ).order_by(Show.heat.desc()).all()

    # 整理数据
    data = [{
        'id': s.id, 'title': s.title, 'cover': s.cover,
        'type': s.type, 'official_url': s.official_url
    } for s in results]

    return jsonify({'code': 200, 'data': data})

# 7.6 轮播图接口（返回热度前4的综艺）
@app.route('/api/carousel', methods=['GET'])
def get_carousel():
    top4 = Show.query.order_by(Show.heat.desc()).limit(4).all()
    data = [{
        'id': s.id, 'title': s.title, 'cover': s.cover, 'official_url': s.official_url
    } for s in top4]
    return jsonify({'code': 200, 'data': data})

# 8. 启动服务
if __name__ == '__main__':
    app.run(debug=True)
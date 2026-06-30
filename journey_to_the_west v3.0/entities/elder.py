from entities.npc_base import NPC


class Elder(NPC):
    can_walk = False

    elder_dialogs = {
        "elder1": [
            "你是跟着唐僧取经的吗？",
            "听说东边的山上有个牛魔王，厉害得很！",
            "我们这村子叫长安城外，是取经的起点。",
            "前方的路可不好走，到处是妖怪。",
            "我种了一辈子地，从没见过像你们这样的出家人。",
            "那孙悟空可是齐天大圣，有七十二变！",
            "你要去雷音寺？那可远着呢，要经过九九八十一难。",
            "俺老汉虽是个庄稼人，但也知道这取经路凶险。",
        ],
        "elder2": [
            "圣僧一路辛苦了，喝口水吧。",
            "我听说取经路上有很多女妖怪，你可要小心。",
            "唐僧肉吃了能长生不老，所以妖怪们都想抓他。",
            "你有没有见过南海观音菩萨？她可慈悲了。",
            "我每天都在佛前祈祷，愿你们平安归来。",
            "听说花果山的猴子们都盼着大圣回来呢。",
            "你要是见到了唐僧，替我问他一声好。",
            "愿佛祖保佑你们取经成功！",
        ],
        "elder3": [
            "客官，要买点干粮路上吃吗？",
            "取经路上可没有这么多好东西卖。",
            "我走南闯北做生意，就数这条路最凶险。",
            "听说前方有个火焰山，过都过不去。",
            "你那金箍棒可真威风，是从哪儿得来的？",
            "我这儿有从西域进的宝贝，你要不要看看？",
            "做买卖讲究诚信，跟你们取经一样，都是修行。",
            "路上要是遇到妖怪，就报我老张的名字，管用！",
        ],
        "elder4": [
            "施主可是去西天取经的？",
            "佛经上说，心诚则灵，取经之路在于修心。",
            "唐三藏乃是金蝉子转世，注定要取回真经。",
            "你可知这真经有何用？能度化众生，造福苍生。",
            "《心经》有云：色即是空，空即是色。",
            "取经路上的每一难，都是一次修行。",
            "我在此研习佛法多年，就是在等取经人到来。",
            "真经不可轻传，你们定要历经磨难方能取得。",
        ],
    }

    elder_names = {
        "elder1": "老农",
        "elder2": "姑娘",
        "elder3": "商人",
        "elder4": "书生",
    }

    def __init__(self, x, y, elder_type="elder1", name=None, dialog=None):
        if name is None:
            name = self.elder_names.get(elder_type, "长老")
        if dialog is None:
            dialog = self.elder_dialogs.get(elder_type, self.elder_dialogs["elder1"])
        super().__init__(x, y, elder_type, name, dialog)

    def get_animation_frames(self, direction=None):
        return self.sprites.get("down", [])

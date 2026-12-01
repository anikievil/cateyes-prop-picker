# 把 props.js 的每件道具轉成「灰底商品照」生圖提示詞，輸出 生圖清單.json（id → 提示詞），給批次生圖用。
# 用法：python3 生圖清單.py [只產還沒有圖的]
# 生好的圖存成 img/<id>.jpg，網頁就會自動顯示。
import json, re, sys, pathlib, subprocess
STYLE_WORD = {'韓式烤肉': '韓式餐桌', '美式餐車': '美式漢堡店', '台式熱炒': '台式海產店', '台式手搖茶飲': '台式茶飲店', '日式拉麵店': '日式食堂', '越南河粉店': '越南小館', '牛排鐵板館': '牛排館', '海邊海鮮店': '海邊餐廳', '甜品冰店': '冰品店', '歐式烘焙店': '歐式鄉村廚房', '泰式小吃店': '泰式小館', '巧克力工坊': '甜點工坊', '起司熟食': '歐式熟食店', '生蠔海鮮吧': '海港小酒館', '果汁吧': '明亮輕食店', '美式煙燻烤肉': '美式後院餐桌', '彌月甜點桌': '彌月慶祝桌', '莓果季': '初夏果園'}   # 名稱裡有物件的風格改用氛圍詞，不然 AI 會把「餐車」「烤肉」畫出來

here = pathlib.Path(__file__).parent
js = (here / 'props.js').read_text(encoding='utf-8')
props = json.loads(subprocess.run(['node', '-e', js + ';console.log(JSON.stringify(PROPS))'],
                                  capture_output=True, text=True, check=True).stdout)

# 質感底線（10-30 使用者要求「避免太 low 沒格調」）：節慶風格 AI 會自己加印花、蝴蝶結、亮片，變廉價
TASTE = '設計極簡、高級精品質感、真實材質（陶、木、亞麻、黃銅、玻璃），低飽和配色，不加節慶印花、蝴蝶結、亮片或卡通圖案，不廉價、不塑膠感'

# 節慶要台灣在地感（10-30 使用者：「一定要改成台灣用法跟文字，不要中國感覺」）
TW = '，台灣在地生活感，不要中國大陸風格的大紅大金、流蘇、元寶、中國結'

def prompt(p):
    return base(p).replace('風格道具，', '風格道具' + TW + '，', 1) if p['style'].startswith('節慶') else base(p)

def base(p):
    if p['cat'] == '後景' and '失焦' in p['name']:  # 失焦場景後景（11-03 使用者喜歡春日野餐的樹蔭綠意失焦）：有前後層次的環境，整張模糊
        return (f"{p['name']}：{STYLE_WORD.get(p['style'], p['style'])}風格的環境後景照片，大光圈淺景深、整張柔和失焦，只有色塊、光影與光點，沒有清楚輪廓的物件，整張完全失焦模糊成柔和色塊與光暈，沒有任何可辨認的桌椅、燈籠、麵包、瓶罐、窗框輪廓，"
                f"有前後層次與空間深度，當作合成餐飲照用的後景，畫面下緣不要出現桌面，{TASTE}，無文字、無人物、無 logo。")
    if p['cat'] in ('桌面', '後景'):  # 材質類：拍滿版平面材質，不是單一物件
        return f"{p['name']}的材質特寫照片，平面填滿整個畫面，柔和均勻光線，{p['style']}風格，{TASTE}，無文字、無物件、無人物。"
    if p['cat'] == '布料':  # 不寫清楚 AI 會畫成袋子、髮圈、燈籠（10-30 實測）
        return (f"一塊{p['name']}，自然摺疊平放，只有布料本身（不是袋子、不是包包、不是燈籠、不是衣服），{STYLE_WORD.get(p['style'], p['style'])}風格道具，{TASTE}，"
                f"置中，商品攝影，淺灰色無縫背景（#E9E6E1），柔和頂光、淡淡接觸陰影，約 30 度俯角，無文字、無 logo、無人物、無食物。")
    if p['cat'] in ('容器', '墊高'):  # 節慶風格 AI 會自己放月餅（10-30 實測）
        return (f"空的{p['name']}，上面完全沒有任何東西，{STYLE_WORD.get(p['style'], p['style'])}風格道具，{TASTE}，單一物件置中，商品攝影，淺灰色無縫背景（#E9E6E1），"
                f"柔和頂光、底部有淡淡接觸陰影，約 30 度俯角，物件完整入鏡、四周留白，無文字、無 logo、無人物，沒有任何食物或點心。")
    if p['cat'] == '食材':  # 原料：一小組、生的、不是料理（11-02 加）
        return (f"{p['name']}，生的原料本身，只有這一樣食材、旁邊沒有其他食材或配料（不是做好的料理、不是飲料、沒有盤子以外的餐具、沒有擺飾、不放烤爐、烤盤、烤架、推車、餐車或任何大型器具，直接放在素色淺盤或桌面上），{STYLE_WORD.get(p['style'], p['style'])}風格道具，{TASTE}，置中，商品攝影，淺灰色無縫背景（#E9E6E1），"
                f"柔和頂光、底部有淡淡接觸陰影，約 30 度俯角，完整入鏡、四周留白，無文字、無 logo、無人物、無包裝。")
    # 只有這件東西：野餐、手搖風格會畫成整個場景或一杯飲料（10-30 實測）
    return (f"{p['name']}，只有這一件東西本身，不是場景、不是飲料、旁邊沒有其他物件，{STYLE_WORD.get(p['style'], p['style'])}風格道具，{TASTE}，單一物件置中，商品攝影，淺灰色無縫背景（#E9E6E1），"
            f"柔和頂光、底部有淡淡接觸陰影，約 30 度俯角，物件完整入鏡、四周留白，無文字、無 logo、無人物。")

only_missing = len(sys.argv) > 1
out = {p['id']: prompt(p) for p in props if not (only_missing and (here / 'img' / f"{p['id']}.jpg").exists())}
(here / '生圖清單.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(out), '件')

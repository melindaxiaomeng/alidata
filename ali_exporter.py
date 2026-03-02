import requests
import pandas as pd
import time
import json
import os

# ================= 配置区域 =================

# 【步骤 1】填入 API 链接
# 请填入 Network 面板中 Fetch/XHR 类型的请求链接
API_URL = "https://fbi.lazada.com/fbi/.json?action=report/WidgetAction&event_submit_doGetWidgetData=true&componentName=pivot-table&_widgetId=nh8g2t6e&_ts_=mm8n0udb" 

# 【步骤 2】填入 Cookie
# 请填入 Request Headers 中的 Cookie
COOKIE = "appInfo=ae_ppc_rta,2611581741; t_fv=1768187239035; t_uid=fVt5GW3XG8ueJbFLAQV4QWd6CzITvFH6; cna=RlPrIecagXACASRu5FL1Faj+; LOGIN_MODE=da; DA_APP_NAME=ae_ppc_rta; DA_TOKEN_ae_ppc_rta=0e92881d-a25f-4599-af6e-251d30c8ef3e; DA_HEARTBEAT_ae_ppc_rta=FECEF14B12F949B5EF905177A2A98385; t_sid=P0ZgANzOHuVUIsL85ih9h6CbDA2I1i4d; utm_channel=Referral"

# 【步骤 2.5】填入 Referer (关键！)
# 请填入 Request Headers 中的 Referer (通常是一个很长的 URL)
# 必须与浏览器完全一致，否则会报 CORS 错误
REFERER = "https://fbi.lazada.com/dashboard/view/report.htm" 

# 【步骤 3】填入请求参数 (Payload)
# 请填入 Network -> Payload 标签中的完整内容 (JSON格式)
# 看起来像这样: {"widgetId": "...", "params": { ... }}
PAYLOAD_STR = """
{"widgetId":"nh8g2t6e","queryId":"mmcbliqth_n2xwoc","dataType":"unifiedPivot","configs":[{"datasetGuid":29780045,"type":"datasetId"},{"datasetGuid":29780045,"type":"count","config":{"needCount":true}},{"datasetGuid":29780045,"type":"field","config":{"guids":["mmcd2nds3_425vw6","mmcbliytr_jrlcz3","mmcblj1i7_6o14v1","mmcblj46x_eu8jrq","__pivotsigma__","mmcbm7afr_fjet9c","mmcblk4s3_qo0akt","mmcblk4s3_qo0akt_day|ratio-lastday"]}},{"datasetGuid":29780045,"type":"dynamicField","config":{"value":[{"fieldCode":"act_uv"}],"valueType":"extendField"}},{"datasetGuid":29780045,"type":"condition","config":{"id":"u64gczgl","name":"en-u64gczgl","value":{"datePrecision":"day","start":"20260228","end":"20260228"},"valueType":"dateTimeRange"}},{"datasetGuid":29780045,"type":"dateStep","config":{"value":"day","dateFieldGuid":["mmcbm7afr_fjet9c"]}},{"datasetGuid":29780045,"type":"condition","config":{"id":"jz7kboqv","name":"channel","value":"melodong","valueType":"select"}},{"datasetGuid":29780045,"type":"condition","config":{"id":"iiuxowi2","name":"en-iiuxowi2","value":["0ecclk_12p8xf","0vgok5_tvcdym","120201788850550506","21343658778","21786628545","21830880155","22378024544","7ns6cm_59nys0","Melo007564","Melo010182","Melo011619","Melo018970","Melo040421","Melo045927","Melo068443","Melo079574","Melo080970","Melo082172","Melo082231","Melo093757","Melo094625","Melo112348","Melo119568","Melo119704","Melo127473","Melo137007","Melo145020","Melo145231","Melo145586","Melo150053","Melo153910","Melo155614","Melo156121","Melo166814","Melo168806","Melo169234","Melo169907","Melo172105","Melo174744","Melo176888","Melo177505","Melo177568","Melo178783","Melo179481","Melo185214","Melo185323","Melo195598","Melo197878","Melo198273","Melo201969","Melo206475","Melo209509","Melo210345","Melo212722","Melo213397","Melo214925","Melo216462","Melo221348","Melo221472","Melo227507","Melo241220","Melo241229","Melo248992","Melo250773","Melo252264","Melo255521","Melo260833","Melo261016","Melo264680","Melo264828","Melo270993","Melo275677","Melo283236","Melo285442","Melo299380","Melo301448","Melo302104","Melo302235","Melo307657","Melo307905","Melo313104","Melo326258","Melo339710","Melo342340","Melo342586","Melo350339","Melo359485","Melo374031","Melo380742","Melo387420","Melo388737","Melo391446","Melo392970","Melo401459","Melo410930","Melo412472","Melo412671","Melo413225","Melo415778","Melo419812","Melo419863","Melo421590","Melo429186","Melo429652","Melo430220","Melo434318","Melo434345","Melo435660","Melo443314","Melo447758","Melo448751","Melo454593","Melo457138","Melo458909","Melo460746","Melo466160","Melo471360","Melo477172","Melo478022","Melo496614","Melo514947","Melo515142","Melo527744","Melo534940","Melo538045","Melo538504","Melo540364","Melo546211","Melo550882","Melo552727","Melo554425","Melo555694","Melo559504","Melo563103","Melo570274","Melo577198","Melo580751","Melo590181","Melo591329","Melo598161","Melo600882","Melo601687","Melo606236","Melo611473","Melo614378","Melo614854","Melo616630","Melo636075","Melo640244","Melo642148","Melo647657","Melo651690","Melo658617","Melo661288","Melo664873","Melo671425","Melo675100","Melo677285","Melo679332","Melo694281","Melo694659","Melo697010","Melo697920","Melo701940","Melo702895","Melo710869","Melo714762","Melo718509","Melo732525","Melo748099","Melo753272","Melo758369","Melo766579","Melo770469","Melo776006","Melo776257","Melo777521","Melo780268","Melo783442","Melo783885","Melo788038","Melo790104","Melo791050","Melo796998","Melo798293","Melo808820","Melo812129","Melo814183","Melo817175","Melo820057","Melo825370","Melo835659","Melo846540","Melo859079","Melo860256","Melo862945","Melo865489","Melo879517","Melo880959","Melo883322","Melo884061","Melo886063","Melo887149","Melo889110","Melo890231","Melo894648","Melo898535","Melo902232","Melo903312","Melo910981","Melo911819","Melo914080","Melo915576","Melo924863","Melo925725","Melo928398","Melo958518","Melo959153","Melo974436","Melo976862","Melo979805","Melo988894","Melo991272","Melo992829","Melo999362","MeloDong_8_New_IOS_DE_Purchase_Auto_CPI_ALL_DE_AP_Video_20250314_singlesday","TOTAL","d1ns54_ky409k","dhjq0h_21uw63","jg33aw_w9iqbh","pzypbn_zliww5","swp283_ytxwn1","ttso4v_2yq3eu","{payment_id}"],"valueType":"multiSelect"}},{"datasetGuid":29780045,"type":"condition","config":{"id":"pqllxf1r","name":"en-pqllxf1r","value":["19mobi_int","Facebook Ads","None","aaronlengb1_int","abcdeadsmhq_int","ableguideog_int","acolombesou_int","admaxpher2j_int","admaxpherre_int","adsants_int","adsfevers_int","adsglob_int","adsyoungs_int","advertisirh_int","advertoasi8_int","affiliatewq_int","aintcoay_int","aixenprovmr_int","allmyfit_int","alphaaisov2_int","amcambodi2g_int","anisotrop7ii_int","annapolisp1_int","antirobotman_int","appsgoose55_int","appsswanzn_int","argenteuixq_int","arrivemoovit_int","autokwai2f_int","bahamasoy0si_int","banglades2z_int","bbordeaux25_int","beaverspq03_int","belfastloihj_int","blackknight_int","blazepulte_int","boosteradz_int","brilldia_int","buzzbuild2d_int","byteblitrn_int","capingfreyr_int","capribonea_int","captivinerh_int","cardiffveyn_int","casartrou52_int","casartroupi_int","catchermobi_int","cayenneisse_int","cemichaloa3_int","chatmobi0s_int","chevalierazj_int","chillmobika_int","chlaameomdm_int","chlaameomdm_intt","chocoadsseqg_int","clermontf3jj_int","climbmob0bi_int","cocamobi_int","cocotechsg7_int","commonweadi_int","connectinvs_int","contactin5z_int","createrrokmi_int","cruelsun5rh_int","cunningviqx_int","dataflarla_int","demreofco1h_int","diamondinsb_int","divaer_int","dominican9_int","dragonad_int","dreamreadoq_int","dreamseas_int","easytreadb9k_int","ecomtargets_int","elsalvado49_int","emberplmoem_int","emberpulbqg_int","emusechregg_int","entrepicare_int","eritreael7s_int","esolvehubbk_int","explorerads_int","fineinvenp5_int","flustreams_int","flybirdad_int","flycloudy_int","folderplanet_int","forwadiib_int","fridayadsdg_int","frintmobi7m_int","genuityzo5m_int","globalimpsl_int","globallnesz_int","gogosicxe_int","goodwewortq_int","googleadwords_int","greatofth6i_int","greedybosmk_int","grenobleopx_int","gulutechsxb_int","harvistas4r_int","hawkey_int","heidelbergy_int","holaadssllo_int","holyog_int","hotadsmart_int","hubtechsd6i_int","hulagirlbr5_int","hullhadle93_int","ideaspaced9_int","innertec5dl_int","innogohub8n_int","inputstar5q_int","invinciblgy_int","joyexplorhrk_int","kelaboril6e_int","kenarrowmd_int","kenarrowsoi_int","landothub52_int","laseinerod_int","lattemoon_int","leadliftet3_int","leadsolarlh_int","learnshapwm_int","leehhavreye_int","liptovskmikul_int","livesoutetd_int","lovelive_int","luminaste07_int","machinettwl_int","maisonsal79k_int","makeflarenq_int","mancheste8eg_int","massiveidb4_int","meggtagow_int","microads0y_int","mintegral_int","mmangonutmi_int","mobilesjoy_int","moecosphezz_int","montauban5dj_int","mouseboardtech_int","moxwise_int","myfreestar_int","myloconet5zi_int","nantesliloh_int","nanteslilu9k_int","natumonyo2f_int","neonfleet46_int","networkjo07_int","newcoopervw_int","nexaerro4a_int","nextgensyi7_int","nexuschoep_int","nexuswaxm62_int","nexuswxmov0i_int","nokoiceava_int","nothumber0ch_int","novacasouy_int","novasinom7_int","novasinom7_int_int","ocallyadvzok_int","ocarzom6s_int","ocmdigitalonl_int","octooctopus_int","oidunixa9_int","okeyuskk_int","olderlyfowq_int","omnisyxnk_int","paperdigiuy_int","parykeesw_int","pawspusexvk_int","paysecurejl_int","peakadmomvio_int","perpignandv_int","pid=nothumber0ch","pid=polynewwo6q","pinjamanpedia_int","pinnabursna_int","pixelpion2m_int","pixelsoozv_int","plainad_int","platypusmym","playwires_int","pokmonk4l","pokmonk4l_int","polynewwo6q_int","poolparty9ck","poolparty9ck_int","postimeleve_int","powerofad3u_int","priatetec7l_int","protradin6c_int","psychedelwi_int","pulpeakam_int","puukikolb_int","qichengmedia_int","qjojav5_int","quariise27_int","quollspos7n_int","rabbitmob5nh_int","raconbid_int","returnstoj2g","returnstoj2g_int","rixmedia9f_int","saintmalo2z_int","saruadssfz_int","scepcoins_int","sharethroq1_int","sightswori7_int","snakedude3r_int","socialsprt5f_int","solosumant_int","spectrabulq_int","spicyyb3_int","spisknovves_int","stascentof_int","stegtgusr6_int","stellarasr6_int","stnvideo_int","stonemoon5d_int","strasbourm5_int","strasbourt9i_int","supermedityh_int","suplayonenine_int","swiftcado0s_int","swordsmit_int","takikiyof_int","tasmanian8b_int","techgloryr7_int","techhhub9w_int","techpulhui6_int","thebratislava_int","theparyqeov_int","tinyfanta61_int","tiptopmob85_int","tokyoad_int","unihatterh3_int","upsflyer_int","valuesris74_int","vanguarde66_int","vanguardsiy_int","vertexnoi2_int","villeurbapt_int","visioncravio_int","vooqtraded2_int","wallabiesxq_int","whaleadzlpi_int","whizzyinvd7k_int","wlarobisd_int","wldon95_int","xixiecuadmn_int","xyzmoose_int","youngurts_int","zelmamobid9_int","zephyzeno5_int","zesspace01_int","zhongya_int"],"valueType":"multiSelect"}},{"datasetGuid":29780045,"type":"condition","config":{"id":"51rifxca","name":"en-51rifxca","value":["AD","AE","AF","AG","AI","AL","AM","AO","AQ","AR","AS","AT","AU","AW","AX","AZ","BA","BB","BD","BE","BF","BG","BH","BI","BJ","BL","BM","BN","BO","BQ","BR","BS","BT","BW","BY","BZ","CA","CC","CD","CF","CG","CH","CI","CK","CL","CM","CN","CO","CR","CU","CV","CW","CX","CY","CZ","DE","DJ","DK","DM","DO","DZ","EC","EE","EG","ER","ES","ET","EU","FI","FJ","FK","FM","FO","FR","GA","GD","GE","GF","GG","GH","GI","GL","GM","GN","GP","GQ","GR","GT","GU","GW","GY","HK","HN","HR","HT","HU","ID","IE","IL","IM","IN","IO","IQ","IR","IS","IT","JE","JM","JO","JP","KE","KG","KH","KI","KM","KN","KP","KR","KW","KY","KZ","LA","LB","LC","LI","LK","LR","LS","LT","LU","LV","LY","MA","MC","MD","ME","MF","MG","MH","MK","ML","MM","MN","MO","MP","MQ","MR","MS","MT","MU","MV","MW","MX","MY","MZ","NA","NC","NE","NF","NG","NI","NL","NO","NP","NR","NU","NZ","None","OM","PA","PE","PF","PG","PH","PK","PL","PM","PR","PS","PT","PW","PY","QA","RE","RO","RS","RU","RW","SA","SB","SC","SD","SE","SG","SH","SI","SJ","SK","SL","SM","SN","SO","SR","SS","ST","SV","SX","SY","SZ","TC","TD","TG","TH","TJ","TL","TM","TN","TO","TR","TT","TV","TW","TZ","UA","UG","UK","US","UY","UZ","VA","VC","VE","VG","VI","VN","VU","WF","WS","YE","YT","ZA","ZM","ZW"],"valueType":"multiSelect"}},{"datasetGuid":29780045,"type":"condition","config":{"id":"8vn747js","name":"en-8vn747js","value":["TOTAL"],"valueType":"multiSelect"}},{"datasetGuid":29780045,"type":"condition","config":{"id":"6el1ekjm","name":"en-6el1ekjm","value":"TOTAL","valueType":"text"}},{"type":"virtualField","datasetGuid":29780045,"config":{"zipped":"eJxtULtOAzEQ/BdXIB0SCCTEdSiIMqIIKYii02KvIxM/DtsHRAGJL6BC8AXUoaCj4G8uv8E650MUcbU7Mzue3cmSeZTo0XJkJTOGX+v5UTisbt0+zCMrmLLco0EbWblkcVEnmbJCcYjOEz9rlNgyWQlYPHqIyu1pCJE60nJnpZolI9AKwhBMcmvfPtuf5/br+3K8075/rF9W7ep1dyM3dRNx1H2aOvCYcaoGf24CIp4r1H0QcwzSV/IG4wkn/R34s14RWDmZFkwo87/NjiO3/QY93QVp6kq4e1vV6Hm6S8GoUk6MQTfEH/R9lnerp4gZ6FjCpHpAkZLlSZawRuuLjWCQ9y0l6IAUgs44JDbjp+EKvcvsE73pLwGUpy4="}},{"datasetGuid":29780045,"type":"drillDownExpandPath","config":{"paths":[]}},{"datasetGuid":29780045,"type":"drillDownExpandPath","config":{"paths":[]}},{"datasetGuid":29780045,"type":"pagination","config":{"limit":20,"offset":20}}],"reportIdToken":"XzLb43YGmWMmsZJEl3R2xj+jP/Q9LzHceix7Q6VJLU0JJqyWSGEIt8UByjqQlyi1DffYlR28nqAW5Y3lDZq8THW1So5yKBFewRdgcUne41GoHuQHYIUwoQRhoWN0vHE9iSRZRE5tKQlRGC6SEHc12CeFA52B/4NglqDnOSd7QPr4wHoKmiEvPTRZjLOf7LfnPj46K6torgrU9hpukFZLWgHV9X9AtzbILRay9YF7B5LrUzBeu0FQGlMdGrMHZQGk+mJztzVlpqjPsWWQc5V9Y6Et7D7nvqXgn/H3zhtZyVAaJVFF0C365679qv1Lmb3LKJlrD9dAYzatiSJsfJRmzA==","secureParams":"AotMvfwiV0FQwADVg+s0bh9AOyyOQUPnWApUSTqXojuNoD0GNyW1R+D0/aWFmm78Qk/f/0LKjx+ExPrXdrG4ceHixeKi+/HG5Q955Tpyv6hdrh8DTH3VNXSdqV41zwzqxwmSOUnIfo9yZ4VB8/mMddyqsee3XSbC9lxdsoH7pqrKiBfX3q4DHq0cOKSxjbirMskMp+b3D3M+j9cgoDbLAiE5/duTI+YCEapyuB+UsWdD7nGWzAO3jJjU9zn9RgX8QXm09TMKVAZV8JHE49f0W9+xD4OpfzfpmTzkVQhaQdI7b1WhMN9TpAj8FkalLtGhJcTGTsGzaov4SYgleX8mxQ==","metaTime":"2026-01-08 17:33:34","needDebugInfo":false,"reportId":399399}

"""

# 【步骤 4】参数配置
PAGE_SIZE = 50             # 每次尝试拉取的条数
PAGE_PARAM = "page"         # 分页参数名 (根据截图推测可能是 page 或 pageNo)
SIZE_PARAM = "pageSize"     # 条数参数名 (根据截图推测可能是 pageSize 或 limit)

# 数据提取路径 (根据您的截图，数据在 data -> value 中)
DATA_PATH = ["data", "value"] 

# ===========================================

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Safari/537.36",
    "Cookie": COOKIE,
    # 根据截图，必须使用 application/x-www-form-urlencoded
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://fbi.lazada.com",
    # 这里的 Referer 需要尽可能与浏览器保持一致
    "Referer": REFERER,
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Accept-Language": "zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7,zh-CN;q=0.6",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Priority": "u=1, i",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}

def get_nested_data(data, path):
    """根据路径获取嵌套字典中的数据"""
    for key in path:
        if isinstance(data, dict) and key in data:
            data = data[key]
        else:
            return None
    return data

def fetch_all_campaigns():
    all_records = []
    page = 1
    
    print(f"🚀 开始抓取数据...")
    print(f"目标接口: {API_URL}")
    print("-" * 50)

    # 调试信息：打印 API_URL 的值
    print(f"DEBUG: API_URL = '{API_URL}'")

    # 简单的 URL 检查
    if "http" not in API_URL:
        print("❌ 错误: API_URL 未配置，请在脚本顶部填入正确的链接。")
        return []
    if "请在此处" in API_URL or "请在此处" in COOKIE:
        print("❌ 错误: 请先在脚本顶部配置 API_URL 和 COOKIE。")
        return []

    # 准备 Payload
    payload = {}
    use_post = False
    
    if "请在此处" not in PAYLOAD_STR and PAYLOAD_STR.strip():
        try:
            # 尝试解析 Payload 字符串
            payload = json.loads(PAYLOAD_STR)
            use_post = True
            print("✅ 已识别到 Payload 配置，将使用 POST 方式请求。")
        except json.JSONDecodeError:
            print("⚠️ 警告: Payload 格式不正确，请确保它是有效的 JSON 格式。")
            print("尝试自动修复常见格式错误...")
            # 尝试修复：如果开头是 params: {{...}}，则尝试提取内部 JSON
            # 这里简单做一下，如果失败就提示用户重新复制
            try:
                # 这种复杂修复很难保证，还是提示用户吧
                pass
            except:
                pass
            print("❌ 自动修复失败，请检查粘贴的内容是否为纯 JSON。")
            print("暂时尝试使用 GET 方式请求...")

    while True:
        try:
            print(f"正在请求第 {page} 页...", end="", flush=True)

            if use_post:
                # 尝试在 Payload 中查找并更新分页参数
                # 常见的分页位置有: payload['page'], payload['params']['page'], payload['pagination']['page']
                # 这里做一个简单的递归查找更新，或者直接更新最外层
                
                # 策略: 如果 payload 里有 params 字段，通常分页在里面
                if "params" in payload and isinstance(payload["params"], dict):
                    payload["params"][PAGE_PARAM] = page
                    payload["params"][SIZE_PARAM] = PAGE_SIZE
                else:
                    payload[PAGE_PARAM] = page
                    payload[SIZE_PARAM] = PAGE_SIZE
                
                # 注意：由于使用了 x-www-form-urlencoded，我们需要对 payload 进行特殊处理
                # 如果 payload 中包含嵌套字典/列表（例如 params），通常需要将其序列化为 JSON 字符串
                # 否则 requests 会尝试将其作为列表处理，导致服务器解析失败
                
                form_data = {}
                for k, v in payload.items():
                    if isinstance(v, (dict, list)):
                        form_data[k] = json.dumps(v, separators=(',', ':')) # 紧凑格式
                    else:
                        form_data[k] = v
                
                # 使用 data 参数发送 form-urlencoded 数据
                response = requests.post(API_URL, headers=HEADERS, data=form_data, timeout=30)
            else:
                params = {
                    PAGE_PARAM: page,
                    SIZE_PARAM: PAGE_SIZE,
                }
                response = requests.get(API_URL, headers=HEADERS, params=params, timeout=30)
            
            # 尝试解析 JSON
            try:
                json_data = response.json()
            except json.JSONDecodeError:
                print(f"\n❌ 响应不是有效的 JSON。")
                print(f"可能原因: URL 填错了 (填成了网页链接) 或 Cookie 失效。")
                print(f"返回内容预览: {response.text[:200]}")
                break

            # 提取列表数据
            items = get_nested_data(json_data, DATA_PATH)
            
            # 如果没找到数据，打印调试信息
            if items is None:
                print(f"\n❌ 未找到数据。")
                # 避免打印太长的错误信息
                print(f"完整响应内容: {json.dumps(json_data, indent=2, ensure_ascii=False)[:1000]}...")
                break
                
            count = len(items)
            print(f" 获取到 {count} 条数据。")
            
            if count == 0:
                print("🏁 当前页无数据，抓取结束。")
                break
                
            all_records.extend(items)
            
            # 只有当获取条数确实等于请求条数时，才认为可能还有下一页
            # 但为了保险起见（防止服务器强制限制条数），只要有数据就继续翻页，直到取不到数据为止
            
            page += 1
            time.sleep(0.5) # 防封限速
            
        except Exception as e:
            print(f"\n❌ 发生异常: {e}")
            break

    return all_records

def save_to_excel(data, filename="campaign_export.xlsx"):
    if not data:
        print("⚠️ 没有数据可保存。")
        return

    print("-" * 50)
    print(f"正在合并 {len(data)} 条数据并导出到 Excel...")
    
    try:
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        print(f"✅ 导出成功！文件: {os.path.abspath(filename)}")
    except Exception as e:
        print(f"❌ Excel 导出失败: {e}")
        try:
            csv_file = filename.replace(".xlsx", ".csv")
            df.to_csv(csv_file, index=False, encoding='utf-8-sig')
            print(f"✅ 已备份为 CSV: {csv_file}")
        except:
            pass

if __name__ == "__main__":
    campaign_data = fetch_all_campaigns()
    if campaign_data:
        save_to_excel(campaign_data)

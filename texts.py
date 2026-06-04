# texts.py
from constants import LANG_KH, LANG_EN, LANG_ZH

LANGUAGES = {
    LANG_KH: {"flag": "🇰🇭", "label": "ភាសាខ្មែរ"},
    LANG_EN: {"flag": "🇬🇧", "label": "English"},
    LANG_ZH: {"flag": "🇨🇳", "label": "简体中文"},
}

TEXTS = {
    LANG_KH: {
        "start": (
            "សូមស្វាគមន៍មកកាន់សារអេឡិចត្រូនិចរបស់ *V-Lex Law Office!* \n\n"
            "សូមអរគុណសម្រាប់ការទំនាក់ទំនងមកកាន់យើងខ្ញុំ។ "
            "ក្រុមការងាររបស់យើងត្រៀមខ្លួនជានិត្យសម្រាប់ផ្តល់ព័ត៌មាន និងសេវាកម្មផ្នែកច្បាប់ "
            "ដោយមានវិជ្ជាជីវៈ និងភាពទទួលខុសត្រូវខ្ពស់។\n\n"
            "សូមជ្រើសរើសប្រភេទនៃការងារខាងក្រោម៖"
        ),
        "language_prompt": (
            "🌐 សូមជ្រើសរើសភាសារបស់អ្នក៖\n"
            "🌐 Please select your language:\n"
            "🌐 请选择您的语言："
        ),
        "auto_reply": (
            "សូមអរគុណចំពោះសាររបស់អ្នក!\n"
            "ក្រុមការងាររបស់យើងនឹងទំនាក់ទំនងតបឲ្យបានឆាប់តាមដែលអាចធ្វើទៅបាន។"
        ),
        # Button labels
        "btn_book_meetup": "📅 ការកំណត់ពេលណាត់ជួប",
        "btn_court_case": "⚖️ សេវាកម្មផ្នែកតុលាការ",
        "btn_land_case": "🛖 សេវាកម្មផ្នែកសុរិយោដី",
        "btn_regis_case": "🏢 សេវាចុះបញ្ជីពាណិជ្ជកម្ម",
        "btn_req_call": "📞 ទាក់ទងក្រុមការងាររបស់យើង",
        "btn_req_loca": "📍 ទីតាំងការិយាល័យរបស់យើង",
        "btn_back": "⬅️ ត្រឡប់ក្រោយ",
        "btn_home": "🏠 ទៅមុខទំព័រដើម",
        # Responses for each menu item
        "resp_book_meetup": "សូមផ្តល់ព័ត៌មានអំពីការណាត់ជួប៖ ថ្ងៃ ម៉ោង ទីតាំង និងគោលបំណង។",
        "resp_court_case": "សូមផ្តល់ព័ត៌មានអំពីករណីតុលាការ៖ ប្រភេទ ក្បាលលិខិត ព័ត៌មានដែលពាក់ព័ន្ធ។",
        "resp_land_case": "សូមផ្តល់ព័ត៌មានអំពីករណីដីធ្លី៖ ចុះបន្ទុក ផ្ទេរកម្មសិទ្ធិ ឯកសារដែលពាក់ព័ន្ធ។",
        "resp_regis_case": "សូមផ្តល់ព័ត៌មានអំពីការចុះបញ្ជីអាជីវកម្ម៖ ប្រភេទ ឈ្មោះ ឯកសារដែលពាក់ព័ន្ធ។",
        "resp_req_call": "សូមផ្តល់ពេលវេលាដែលងាយស្រួលឱ្យយើងទាក់ទង និងមូលហេតុដែលអ្នកចង់ឱ្យទាក់ទង។",
        "resp_req_loca": (
            "🏢 *ទីតាំង V-Lex Law Office:*\n\n"
            "អគារ CITY TOWER, ជាន់ទី 2, ឯកតា 2C\n"
            "321 មហាវិថី ម៉ៅសេទុង\n"
            "សង្កាត់ ផ្សារដេប៉ូ 1, ខណ្ឌ ទួលគោក\n"
            "រាជធានី​ភ្នំពេញ, កម្ពុជា។"
        ),
    },
    LANG_EN: {
        "start": (
            "Welcome to the official Telegram of *V-Lex Law Office!* \n\n"
            "Thank you for reaching out to us. Our team is ready to provide you with "
            "professional and responsible legal services.\n\n"
            "Please select the type of service below:"
        ),
        "language_prompt": (
            "🌐 Please select your language:\n"
            "🌐 សូមជ្រើសរើសភាសារបស់អ្នក៖\n"
            "🌐 请选择您的语言："
        ),
        "auto_reply": (
            "Thank you for your message!\n"
            "Our team will get back to you as soon as possible."
        ),
        "btn_book_meetup": "📅 Book Appointment",
        "btn_court_case": "⚖️ Court Services",
        "btn_land_case": "🛖 Land Services",
        "btn_regis_case": "🏢 Business Registration",
        "btn_req_call": "📞 Contact Our Team",
        "btn_req_loca": "📍 Office Location",
        "btn_back": "⬅️ Back",
        "btn_home": "🏠 Back to Main Menu",
        "resp_book_meetup": "Please provide details for the appointment: date, time, location, and purpose.",
        "resp_court_case": "Please provide information about your court case: type, case number, and relevant details.",
        "resp_land_case": "Please provide information about your land case: mortgage, transfer of ownership, and related documents.",
        "resp_regis_case": "Please provide information about business registration: business type, name, and related documents.",
        "resp_req_call": "Please tell us when it is convenient for us to contact you and the reason for the call.",
        "resp_req_loca": (
            "🏢 *V-Lex Law Office Location:*\n\n"
            "CITY TOWER Building, 2nd Floor, Unit 2C\n"
            "321 Mao Tse Toung Boulevard\n"
            "Sangkat Phsar Depo 1, Khan Toul Kork\n"
            "Phnom Penh, Cambodia."
        ),
    },
    LANG_ZH: {
        "start": (
            "欢迎来到 *V-Lex 律师事务所* 官方 Telegram！\n\n"
            "感谢您与我们联系。我们的团队随时准备为您提供专业、负责的法律服务。\n\n"
            "请选择您需要的服务类型："
        ),
        "language_prompt": (
            "🌐 请选择您的语言：\n"
            "🌐 Please select your language:\n"
            "🌐 សូមជ្រើសរើសភាសារបស់អ្នក៖"
        ),
        "auto_reply": (
            "感谢您的留言！\n"
            "我们的团队会尽快与您取得联系。"
        ),
        "btn_book_meetup": "📅 预约会面",
        "btn_court_case": "⚖️ 法院服务",
        "btn_land_case": "🛖 土地相关服务",
        "btn_regis_case": "🏢 商业注册服务",
        "btn_req_call": "📞 联系我们的团队",
        "btn_req_loca": "📍 办公室地址",
        "btn_back": "⬅️ 返回",
        "btn_home": "🏠 返回主菜单",
        "resp_book_meetup": "请提供预约信息：日期、时间、地点以及会面目的。",
        "resp_court_case": "请提供您的法院案件信息：案件类型、案号和相关细节。",
        "resp_land_case": "请提供您的土地相关案件信息：抵押、产权转移及相关文件。",
        "resp_regis_case": "请提供商业注册相关信息：企业类型、名称及相关文件。",
        "resp_req_call": "请告诉我们方便联系您的时间以及希望我们联系您的原因。",
        "resp_req_loca": (
            "🏢 *V-Lex 律师事务所地址：*\n\n"
            "CITY TOWER 大厦，二楼 2C 单元\n"
            "321 毛泽东大道\n"
            "Phsar Depo 1 分区，Toul Kork 区\n"
            "金边，柬埔寨。"
        ),
    },
}

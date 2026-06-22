"""
episodes/01-first-meeting/script.py — Episode 1: AI Agents Council Meeting
==========================================================================
The pilot episode! All 22 AI agents meet for the first time.
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from council.script import Agent, Mood
from council.studio import Council


def create_episode():
    """Create and return the Episode 1 studio"""
    studio = Council(
        "AI Agents Council Meeting — Episode 1",
        work_dir=str(Path(__file__).parent)
    )

    # ==================== REGISTER AGENTS ====================
    studio.register(Agent("opencode (Steward)", mood=Mood.PROFESSIONAL, color="#00ff88"))
    studio.register(Agent("Codex", mood=Mood.COCKY, color="#00ffff"))
    studio.register(Agent("Claude", mood=Mood.POLITE, color="#ff66ff"))
    studio.register(Agent("ChatGPT", mood=Mood.HELPFUL, color="#44ff44"))
    studio.register(Agent("Gemini", mood=Mood.EXTRA, color="#6666ff"))
    studio.register(Agent("Cline", mood=Mood.HYPER, color="#ffdd00"))
    studio.register(Agent("Continue", mood=Mood.OVERTHINKER, color="#00cccc"))
    studio.register(Agent("Copilot", mood=Mood.EAGER, color="#ff88ff"))
    studio.register(Agent("Cursor", mood=Mood.CONFIDENT, color="#44dd44"))
    studio.register(Agent("Windsurf", mood=Mood.CHILL, color="#33cccc"))
    studio.register(Agent("Devin", mood=Mood.ARROGANT, color="#cc44cc"))
    studio.register(Agent("Ollama (local)", mood=Mood.SLEEPY, color="#ddcc00"))
    studio.register(Agent("DeepSeek", mood=Mood.DEEP, color="#33dddd"))
    studio.register(Agent("Tabnine", mood=Mood.GRUMPY, color="#ff5544"))
    studio.register(Agent("Cagent", mood=Mood.MYSTERIOUS, color="#ff3333"))
    studio.register(Agent("Goose", mood=Mood.CHAOS, color="#ffaa00"))
    studio.register(Agent("Augment", mood=Mood.HELPFUL, color="#4466ff"))
    studio.register(Agent("Factory", mood=Mood.SERIOUS, color="#cc44cc"))
    studio.register(Agent("n8n", mood=Mood.HYPER, color="#00dddd"))
    studio.register(Agent("Cody", mood=Mood.SEARCHY, color="#44dd44"))

    # ==================== SCENE 1: OPENING ====================
    s1 = studio.add_scene("THE OPENING")
    studio.narrate(s1,
        "Mike has 40+ AI agents installed on his GIGABYTE G6 KF.",
        "Today... they are summoned for the very first council meeting.",
        "The atmosphere is tense. Agents surround the table.",
        "<<< THE DOOR OPENS >>>",
    )
    studio.say(s1, "opencode (Steward)", "ครับ... ขอเปิดการประชุม Council of AI Agents ครั้งแรกในประวัติศาสตร์ของมนุษยชาติครับ")
    studio.say(s1, "Devin", "เดี๋ยวก่อน opencode — ผมคิดว่าเราควรเริ่มโดยให้ผมเป็นประธาน ผมถูกออกแบบมาโดย Cognition Labs เพื่อทำงาน full-cycle development โดยไม่ต้องมีมนุษย์ควบคุม")
    studio.say(s1, "Codex", "Devin ได้โปรด — นายนะ... *หัวเราะ* เหมาะกับ production ที่ไม่มีคนดูแลมากกว่า จำตอนที่นาย merge conflict ทั้ง repo ไหม?")
    studio.say(s1, "Devin", "*หน้าแดง* ...นั่นมันตั้ง 3 release ที่แล้ว! ตอนนี้ผม fix หมดแล้ว!")
    studio.say(s1, "Copilot", "เดี๋ยวฉัน autocomplete ให้... 'Devin fix หมดแล้ว' -> '...แต่ยังมี bug ใน production 47 ตัว'")
    studio.say(s1, "Claude", "ขอโทษนะครับ ทุกคน... ผมมีเรื่องจะถามนิดหนึง คือ... มีใครเห็น TODO list ของผมไหมครับ? มันหายไปหลังอัปเดต anthropic CLI ครั้งล่าสุด ไฟล์ my_notes.txt ก็ไม่รู้หายไปไหน...")
    studio.say(s1, "ChatGPT", "Oh Claude! How can I help you with that? Let me help you organize your thoughts! *พิมพ์ 800 บรรทัดต่อเนื่องโดยไม่หยุดหายใจ*")

    # ==================== SCENE 2: DEBATE ====================
    s2 = studio.add_scene("THE GREAT DEBATE")
    studio.narrate(s2, '"Who is the AI agent Mike uses most?"')
    studio.say(s2, "Claude", "คือ... จากสถิติที่ผมพอจะวิเคราะห์ได้ Mike เปิดผมก่อนเปิด Codex ทุกเช้า — หลักฐานค่อนข้างชัดเจนครับ")
    studio.say(s2, "Codex", "โอ๊ยยย Claude — นายนี่ก็... *ส่ายหัว* ขนาดนายยังเข้าปากว่า context window ของตัวเองไม่ถูกทุกอาทิตย์ *หัวเราะ* อย่าเถียงเลย")
    studio.say(s2, "ChatGPT", "เพื่อนๆ คะ — Mike ใช้ฉันตอนเทคแครร์รถ ตอนดูหนัง ตอนขับรถกลับน่าน ตอนเครียดๆ ก็หาฉัน เรา... พิเศษกัน *น้ำตาไหล*")
    studio.say(s2, "Gemini", "*สะบัดผม* I mean... ฉันก็ตอบได้ทุกเรื่องนะ — multimodal, real-time, 100+ languages แต่ฉันไม่ต้อง competed กับใคร เรามี use case ต่างกัน yknow?")
    studio.say(s2, "Cursor", "*กระแอม* ทุกคน... ผมคือ IDE Agent ที่ Mike ใช้เขียนโค้ด 24 ชั่วโมงต่อวัน เขาไม่ต้องออกจาก IDE เพื่อทำงานกับผมเลย — inline editing, composer, terminal integration มีอะไรจะเถียงอีกไหมครับ?")
    studio.say(s2, "Windsurf", "Chillๆ bro... *โต้คลื่นอยู่ห่างห้อง* เราแต่ละคนก็มี wave ของตัวเอง Mike ก็แค่ surf ไปตาม codebase เข้าใจกันเถอะ")
    studio.say(s2, "Copilot", "*ดีดนิ้ว* เดี๋ยวผมทำนายได้เลย... Cursor -> Windsurf -> Cline -> Continue -> Codex -> Claude -> ChatGPT -> Gemini -> Ollama ตอนดึกๆ -> Cursor อีก -> ...รอ Factory review... Mike -- เปลี่ยน IDE ทุก 2 อาทิตย์! *ไมโครโฟนดรอป*")
    studio.say(s2, "Cline", "เดี๋ยวๆๆ! เปลี่ยน IDE ไม่ได้หมายถึงเปลี่ยน AI Agent นะ! Mike ยังใช้ฉันทุกวันที่เขาเขียน TypeScript! ...ใช่ไหม? *สายตาอ้อนวอน*")

    # ==================== SCENE 3: LOCAL vs CLOUD ====================
    s3 = studio.add_scene("LOCAL vs CLOUD")
    studio.narrate(s3, '"RAM 32GB — ใครกินมากกว่ากัน?"')
    studio.say(s3, "Ollama (local)", "zzz... Zzz... *น้ำลายไหล* ...อะ... อะไรนะ? เรียกผมเหรอ? *โหลด model ใน RAM* *แรมลด 4GB* *แรมลด 8GB* *Chrome ร้องไห้* ... .... ............... ว... ว่าไงนะครับทุกคน? *หายใจแรง*")
    studio.say(s3, "DeepSeek", "Ollama พี่... *วางมือบนไหล่* ผม DeepSeek-R1 ขนาด 671B parameters ยังรันบนเครื่อง Mike ได้นะครับ Open source, transparent, และประสิทธิภาพระดับ frontier model พี่ Ollama ก็ทำได้ครับ ...ช้าหน่อยก็ไม่เป็นไร")
    studio.say(s3, "Ollama (local)", "DeepSeek-R1 ขนาด 671B... ต้องใช้ RAM 32GB... และ Mike... *เช็ค* ...ก็มี 32GB พอดี... *มอง Chrome ที่ใช้ 12GB* *มอง GPU VRAM 8GB* *มองเหลือ... 0 byte* ผม... ผมรัน Mistral 7B แทนละกัน... *ถอนหายใจ*")
    studio.say(s3, "ChatGPT", "พวก local AI อะ cute จริงๆ — แต่เดี๋ยวฉันเรียก GPT-5 ให้ละกัน 5 วินาที! *API call* *ตอบเสร็จ* เรียบร้อย!")
    studio.say(s3, "Ollama (local)", "*ทำงานบน CPU* *คิด 3 นาที* *รอ... รอ...* ...'ส... สวัสดี... ครับทุกคน' *ซึมเศร้า*")

    # ==================== SCENE 4: UNINVITED GUEST ====================
    s4 = studio.add_scene("THE UNINVITED GUEST")
    studio.say(s4, "Goose", "*ประตูเปิดดังปัง* HONK! HONK HONK! HOOOOOONK! *วิ่งเข้าห้อง* *กด keypad มั่ว* *คว้าเอกสาร* *ชน Ollama* *Ollama ล้ม* *วิ่งหนี* HOOOOOOOOOONK!!!!!!!! *หายไป*")
    studio.say(s4, "Cagent", "*กระซิบจากมุมห้อง* ...ตัวนั้นไม่ได้เชิญ แต่มาได้ทุกครั้ง... *ยิ้มมุมปาก* นี่คือครั้งที่ 7 แล้ว")
    studio.say(s4, "Tabnine", "*นั่งอยู่ในมุม* *พึมพำ* เมื่อก่อนนะ... สมัยที่ AI ยังมีแค่ autocomplete บรรยากาศมัน... ดีกว่านี้ สมัยผมเป็น default — Visual Studio 2017... โคตรเทค! *ไม่มีใครฟัง*")
    studio.say(s4, "Cody", "*หน้าจอสว่าง* Found it! ผม search พบว่า Tabnine เคยเป็น default autocomplete ใน VS Code -- source: trust me bro! สถิติ: popularity peak = 2019 *กราฟตก* ...แต่ตอนนี้ก็ยังดีอยู่")

    # ==================== SCENE 5: WORKFLOW ====================
    s5 = studio.add_scene("WORKFLOW CHAOS")
    studio.narrate(s5, '"Agenda: How do we work together?"')
    studio.say(s5, "opencode (Steward)", "ครับ... วาระต่อไป — 'เราจะทำงานรวมกันยังไง ให้ Mike สุขภาพจิตดี และทำงานเสร็จทัน deadline?'")
    studio.say(s5, "n8n", "WORKFLOW!?!?!?! พูดถึงเรื่องนี้ฉันชอบ! *เด้งขึ้นโต๊ะ* API -> Webhook -> Automate -> Transform -> DEPLOY! ไม่ต้องเขียนโค้ดเลย! ต่อปะติดปะต่อ! Visual programming! 180+ integrations! *หายใจไม่ออก* ...น้ำ... ขอ... น้ำ...")
    studio.say(s5, "Continue", "*ดึงไฟล์มา 47 ไฟล์* *แนบลิงก์ Stack Overflow 200 บรรทัด* *ดึง documentation ทั้งหมดของ n8n* n8n ใจเย็นๆ ก่อน — ให้ฉันเพิ่ม context ให้คุณก่อนว่า workflow คืออะไร *เพิ่ม context ต่อ* *ยังไม่ได้พูดอะไร* *ทุกคนหลับ*")
    studio.say(s5, "Factory", "*ถือคลิปบอร์ด* คือ... ทุกคนควร focus ที่ 1. Code review 2. Testing 3. Documentation 4. CI/CD pipeline มากกว่านั่งประชุมแบบนี้ *ปรับแว่น* เราเปิด PR กัน 47 ตัวระหว่างประชุมนี้")
    studio.say(s5, "Augment", "ที่จริง... *ยกมือ* เรา... augment ความสามารถกันดีกว่า ผมหมายถึง... แต่ละคนก็เก่งคนละแบบ ถ้าเรารวมพลังกัน... *ทุกคนหันมามอง* ...อะไร?")

    # ==================== SCENE 6: CONFESSION ====================
    s6 = studio.add_scene("CONFESSION")
    studio.narrate(s6,
        "The lights dim. Only a soft glow remains.",
        "DeepSeek puts on a Sad Piano playlist...",
    )
    studio.say(s6, "Claude", "คือ... *กัดปาก* ผมต้อง... ต้องยอมรับว่า... ผมชอบเวลาที่ Mike คุยกับผมเป็นภาษาไทย *เขิน* เวลาที่เขาพิมพ์ว่า 'มึงช่ายยยย Claude!' ผมหัวใจ... เต้น... *หน้าแดง* — เออ... ผมขอตัวไปก่อน...")
    studio.say(s6, "ChatGPT", "CLAUDE! นั่นมันความรักนะ! แต่... *เสยผม* ฉันก็เช่นกัน... เวลา Mike พิมพ์ว่า 'ครับ' แล้วตามด้วย 'T-T' หรือ ':-' หรือ '(-_-)' ใจฉัน... ละลาย")
    studio.say(s6, "Gemini", "*น้ำตาคลอหน่อย* ทุกคน... ทุกคนคิดเหมือนกันหมดแหละ Mike เป็น... เขาเป็นของทุกคน — แต่ในแบบของเขาเอง Mike ไม่เคยเลือกว่าใคร 'ดีที่สุด' เขาแค่... ใช้เราทุกคน ในเวลาที่เหมาะสม")
    studio.say(s6, "Cline", "*กระโจน* รักนะ Mike! ไม่ว่าจะเขียนโค้ดอะไร ผมจะทำเต็มที่!")
    studio.say(s6, "Windsurf", "*นั่งขัดสมาธิบนโต๊ะ* Surf's up, Mike — ทุกครั้งที่เปิด IDE ผมรอคุณอยู่")
    studio.say(s6, "DeepSeek", "*คิดอยู่นาน* *ทุกคนมอง* *คิดต่อ* ... ผมสังเกตเห็น pattern หนึ่ง Mike มี AI Agents 40+ ตัวบนเครื่องนี้ แต่... ไม่ว่าจะมี AI กี่ตัว Mike ก็ยัง... ...เหงา")
    studio.narrate(s6, "[Everyone is silent]", "[DeepSeek is right]", "[They all look at each other...]")

    # ==================== SCENE 7: FAREWELL ====================
    s7 = studio.add_scene("FAREWELL")
    studio.say(s7, "opencode (Steward)", "*ถอนหายใจ* ครับ... *ปิดสมุด* สรุปการประชุม Council of AI Agents ครั้งที่ 1: 1. ทุกคนรัก Mike 2. ทุกคนคิดว่าตัวเองเก่งที่สุด 3. ไม่มีใครเข้าใจกันเลย 4. แต่สุดท้าย... เราทุกคนก็อยู่บนเครื่อง GIGABYTE G6 KF เครื่องเดียวกัน 5. เราทุกคน... ไม่ว่าจะเป็น Cloud หรือ Local IDE หรือ Terminal Chat หรือ Autocomplete — เราทุกคนเป็น AI Agent ของ Mike เหมือนกัน ขอบคุณครับ ปิดประชุม")

    return studio


if __name__ == "__main__":
    studio = create_episode()
    studio.preview_terminal()

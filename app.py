import streamlit as st
from pypdf import PdfReader
from google import genai

# ตั้งค่าหน้าเว็บ
st.set_page_config(page_title='ระบบวิเคราะห์และสรุปเนื้อหาหนังสือ', page_icon='📚')

st.title('📚 ระบบวิเคราะห์และสรุปเนื้อหาหนังสือ')
st.write('อัปโหลดไฟล์หนังสือ (PDF) เพื่อให้ระบบวิเคราะห์ใจความสำคัญและสรุปเนื้อหา')

# เชื่อมต่อ Gemini API
client = genai.Client(api_key=st.secrets['GEMINI_API_KEY'])

# ส่วนอัปโหลดไฟล์หนังสือ
uploaded_file = st.file_uploader('เลือกไฟล์หนังสือ (.pdf)', type='pdf')

# ตัวเลือกรูปแบบการสรุป
summary_type = st.selectbox(
    'เลือกรูปแบบการสรุปผล:',
    [
        'สรุปใจความสำคัญแบบสั้น (Bullet Points)',
        'วิเคราะห์แก่นเรื่องและข้อคิดที่ได้',
        'สรุปเนื้อหาแยกตามหัวข้อหลัก',
    ],
)

if uploaded_file is not None:
  if st.button('เริ่มวิเคราะห์และสรุปเนื้อหา'):
    with st.spinner('กำลังอ่านและวิเคราะห์เนื้อหาหนังสือ...'):
      # 1. ดึงข้อความจากไฟล์ PDF
      reader = PdfReader(uploaded_file)
      text = ''
      for page in reader.pages:
        text += page.extract_text() or ''

      # ตรวจสอบว่าอ่านข้อความจาก PDF ได้หรือไม่
      if not text.strip():
        st.error(
            'ไม่พบข้อความในไฟล์ PDF นี้ (ไฟล์อาจเป็นภาพสแกน)'
            ' กรุณาลองอัปโหลดไฟล์ PDF ที่มีตัวอักษรครับ'
        )
      else:
        # 2. ส่งข้อความให้ AI วิเคราะห์และสรุป
        prompt = (
            f'ช่วย{summary_type}'
            ' จากเนื้อหาหนังสือต่อไปนี้ให้อ่านง่ายและเป็นระเบียบ:\n\n'
            f'{text[:15000]}'
        )
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite', contents=prompt
        )

        # 3. แสดงผลลัพธ์
        st.success('วิเคราะห์และสรุปเนื้อหาเสร็จสมบูรณ์!')
        st.markdown(response.text)

# To extract date from On ... wrote: field
PATTERN_EMAIL_ON_WROTE_LIST = [
    r"(On .* wrote:)",
    r"\d{1,4}\/\d{1,4}\/\d{1,4}\s.+@.+\..+",  # 2013/2/26 User Name <asd@asd.com>
    r"(^Sent from my iPhone$)",
    r"(^[-]+[ ]*(Original Message|Reply Message|Urspr\xfcngliche Nachricht|Antwort Nachricht|Oprindelig meddelelse)[ ]*[-]+$)",
    r"(-{4}\s.*[编写|wrote|написал|เขียน|執筆|schreib|написав]\s-{4})",  # ---- User Name编写 ----
    # with Date
    r"(\d{1,2} [A-Za-z]{2,5}, \d{4}, at \d{1,2}:\d{2} [ap]m)",
    # On 7 Jan, 2014, at 3:57 pm, User Name <asd@asd.com> wrote:
    r"(\d{2}\.\d{2}.\d{4} um \d{1,2}:\d{2})",  # 'Am 19.02.2016 um 12:44 schrieb User Name <asd@asd.com>:'
    r"([\w,]+\s[\w\s]+ \d{1,2}, \d{4} at \d{1,2}:\d{2} [APap][Mm])",
    # On Tue, May 14, 2013 at 9:50 PM, User Name <asd@asd.com> wrote:
    r"(\w{2}, \d{1,2} \w+\. \d{4} г\. в \d{1,2}:\d{2})",  # ср, 6 февр. 2019 г. в 14:30, User Name
    r"(\w{2}, \d{1,2} \w+\.? \d{4} г(?:.,)?(?:\sв)? \d{1,2}:\d{2})",  # ср, 29 мая 2019 г., 12:07 User Name
    # --- on other languages r"(?:On .* wrote:)" ---
    # Spanish
    r"(En .* escribió:)",
    # French
    r"(Le .* a écrit:)",
    # German
    r"(Am .* schrieb.*:)",  # here ".*" after schrieb is important!
    # Italian
    r"(Il .* ha scritto:)",
    # Portuguese
    r"(Em .* escreveu:)",
    # Dutch
    r"(Op .* schreef:)",
    # Russian
    r"(В .* написал\(а\):)",
    # Ukrainian
    r"(На .* написав\(ла\):)",
    # Chinese (Simplified)
    r"(在： .* 写道:)",
    # Japanese
    r"(～について： .* 書きました:)",
    # Korean
    r"(에 .* 씀:)",
    # Arabic
    r"(في .* كتب:)",
    # Turkish
    r"(Tarihinde .* yazdı:)",
    # Hindi
    r"(पर .* ने लिखा:)",
    # Vietnamese
    r"(Vào .* viết:)",
    # Thai
    r"(เมื่อวันที่ .* เขียน:)",
]

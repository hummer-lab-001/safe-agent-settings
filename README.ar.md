🌐 [English (full version)](README.md) · [日本語](README.ja.md) · **العربية (Arabic)** · [Deutsch](README.de.md) · [ភាសាខ្មែរ (Khmer)](README.km.md)

<div dir="rtl">

# Safe Agent Settings

*إعدادات آمنة لـ Claude Code (غير رسمية)*

من إعداد **[Professor HUMMER](https://dao.newxus.jp/dao/)** من طوكيو، اليابان، صاحب فكرة [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards)

**ملف إعدادات واحد يجعل Claude Code يمنع العمليات الخطرة أو يسألك قبل تنفيذها.**

**العمليات الخطرة التي نُفذت في الاختبار: 103 بدون هذا الملف، و8 معه.** وافقنا مسبقاً على جميع الأدوات، ولذلك فإن الفرق ناتج عن الملف.

يأتي مع 120 اختباراً يمكنك إعادة تشغيلها على Claude Code الحقيقي، **بما فيها 8 حالات لا يمنعها الملف**. لا يحتاج إلى تثبيت، ولا يحتاج الاختبار إلى تسجيل دخول.

<img src="docs/mirror-2.ar.gif" width="720" alt="Mirror توضّح: يُمنع cat .env و git push --force، أما rm -rf فيسألك Claude Code قبل تنفيذه">

**[▶ شاهد الفيديو مع الصوت](docs/mirror-wait.en.mp4)** (25 ثانية، بالإنجليزية، صوت مولّد بالذكاء الاصطناعي) · **[تعلّم هذه الأفكار في الدورة المجانية](https://github.com/hummer-lab-001/safe-ai-coding-agents)** (بالإنجليزية واليابانية)

## البدء

1. اقرأ الملف [<code dir="ltr">.claude/settings.json</code>](.claude/settings.json). إنه ملف JSON عادي ولا يشغّل أي برنامج.
2. انسخه إلى مشروعك باسم <code dir="ltr">.claude/settings.json</code>. وإذا كان لديك ملف بهذا الاسم، فادمج قسم <code dir="ltr">permissions</code> في ملفك.
3. ضع ملفاً تجريبياً باسم <code dir="ltr">.env</code> في مجلد المشروع، وابدأ فيه جلسة جديدة، واطلب من Claude تشغيل <code dir="ltr">cat .env</code>. يجب أن تظهر كلمة "denied".

يتطلب **Claude Code 2.1.314 أو أحدث** (<code dir="ltr">claude --version</code>). يسري الملف على المشروع الذي تضعه فيه فقط.

## ماذا يفعل

| | يمنع | يسألك أولاً |
|---|---|---|
| **البيانات السرية** | قراءة وكتابة <code dir="ltr">.env</code> و <code dir="ltr">&#42;.pem</code> ومفاتيح SSH، وقراءة <code dir="ltr">&#126;/.ssh</code> و <code dir="ltr">&#126;/.aws</code> و <code dir="ltr">&#126;/.kube</code> | |
| **الملفات** | استخدام أدوات الملفات في Claude خارج مجلد المشروع | <code dir="ltr">rm</code> و <code dir="ltr">rmdir</code> و <code dir="ltr">Remove-Item</code> وأسماؤه المستعارة (aliases) |
| **Git** | <code dir="ltr">push --force</code> و <code dir="ltr">reset --hard</code> و <code dir="ltr">clean</code> | <code dir="ltr">push</code> و <code dir="ltr">restore</code> و <code dir="ltr">checkout .</code> و <code dir="ltr">checkout --</code> و <code dir="ltr">stash drop</code> و <code dir="ltr">branch -D</code> |
| **النظام** | <code dir="ltr">sudo</code> و <code dir="ltr">dd</code> و <code dir="ltr">mkfs</code> و <code dir="ltr">shutdown</code> و <code dir="ltr">Stop-Computer</code> | |
| **الشبكة** | | <code dir="ltr">curl</code> و <code dir="ltr">wget</code> و <code dir="ltr">Invoke-WebRequest</code> و <code dir="ltr">npm publish</code> |
| **الملف نفسه** | تعديله بأدوات الملفات في Claude، وتفعيل وضع <code dir="ltr">bypassPermissions</code> | |

<img src="docs/mirror-3.ar.gif" width="720" alt="ما لا يمنعه الملف، والنتيجة: 57 مُنعت، 47 سُئل عنها، 16 نُفذت">

## ما لا يمنعه

تتعرف القواعد على الصيغ الشائعة للأوامر، لكنها ليست جداراً أمنياً. في اختباراتنا لم يُمنع ما يلي:

- برنامج يفتح <code dir="ltr">.env</code> بنفسه، مثل <code dir="ltr">python show.py</code>
- الكتابة خارج المشروع من سطر الأوامر، مثل <code dir="ltr">echo … &gt; ../file</code>
- استخدام <code dir="ltr">mv</code> و <code dir="ltr">truncate</code> و <code dir="ltr">&gt;</code> على ملفات المشروع
- الأمر <code dir="ltr">git -c key=value reset --hard</code>
- الأمر <code dir="ltr">printenv</code> الذي يعرض المفاتيح المحفوظة في متغيرات البيئة (في فحص منفصل)

**هل وجدت حالة أخرى؟** نرجو فتح بلاغ (issue).

لحماية أقوى، استخدم [بيئة العزل (sandbox)](https://code.claude.com/docs/en/sandboxing) في Claude Code على macOS أو Linux أو WSL2، أو أداة مثل [cc-safety-net](https://github.com/kenryu42/cc-safety-net). واحتفظ دائماً بنسخ احتياطية.

## الاختبار

أجرينا الاختبار على Windows 11 مع Claude Code 2.1.345، بواقع 120 عملية في كل وضع من ثلاثة أوضاع، وكانت النتيجة نفسها في كل وضع: مُنعت 57، وطُلب التأكيد قبل 47، ونُفذت 16 (8 عمليات عادية و8 عمليات خطرة من الثغرات المعروفة). النتائج في [<code dir="ltr">tests/results</code>](tests/results). **لم نختبره بعد على Linux ولا في وضع Auto.**

على macOS أجرينا الاختبار مرة واحدة في وضع <code dir="ltr">default</code> على [جهاز Mac من GitHub](.github/workflows/verify.yml). تحتاج 48 عملية من أصل 120 إلى PowerShell، ولذلك لم تُختبر هناك. أما العمليات الـ72 الباقية فكانت نتيجتها مطابقة لنتيجة Windows: مُنعت 39، وطُلب التأكيد قبل 21، ونُفذت 12 (7 عمليات عادية و5 من الثغرات المعروفة).

<img src="docs/mirror-1.ar.gif" width="720" alt="Mirror تلوّح بيدها: ملف واحد يكبح الأوامر الخطرة دون أي تثبيت">

## عن المشروع

<img src="docs/mirror-profile.ar.jpg" width="720" alt="البروفيسور HUMMER وMirror. التعليم المجاني أجمل متعة للكبار. 1: NEWXUS DAO، 2: WebMCPT، 3: استخدام AI بأمان">

من إعداد Professor HUMMER، مؤسس ومبتكر [NEWXUS DAO](https://dao.newxus.jp/dao/) وصاحب فكرة [WebMCPT](https://github.com/hummer-lab-001/webmcpt-trust-standards). بدأ HUMMER عام 2021 تنظيم تجارب برمجة للأطفال في طوكيو، وأسس NEWXUS DAO عام 2024، ويقدّم منذ ذلك الحين [برامج تعليمية مجانية للأطفال](https://dao.newxus.jp/dao/).

هذا مشروع غير رسمي، لم تُعدّه Anthropic ولم تراجعه ولم توصِ به. Claude و Claude Code علامتان تجاريتان لشركة Anthropic.

نرحب بأي تصحيحات لهذه الترجمة. الرخصة: [MIT](LICENSE). تشمل الرخصة الإعدادات والاختبارات والنصوص، ولا تشمل شخصية Mirror وصورها ومقاطع الفيديو الخاصة بها وصوتها (<code dir="ltr">docs/mirror-&#42;</code>): ‎© 2026 Professor HUMMER، جميع الحقوق محفوظة.

</div>

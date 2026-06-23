#!/usr/bin/env python3
"""
LINE Chat — یه فایل، فقط ران کن!
python run.py
"""

import subprocess, sys

# ── نصب خودکار کتابخونه‌ها ──────────────────────────────────────────────────
print("⚡ Installing dependencies...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "websockets", "aiohttp", "-q"])
print("✅ Done!\n")

# ── بقیه import‌ها ───────────────────────────────────────────────────────────
import asyncio, json, hashlib, uuid, threading, webbrowser
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

try:
    import websockets
    from aiohttp import web
except ImportError:
    print("❌ Please run:  pip install websockets aiohttp")
    sys.exit(1)

# ══════════════════════════════════════════════════════════════════════════════
#  HTML / CSS / JS  — همه داخل همین فایل
# ══════════════════════════════════════════════════════════════════════════════
HTML = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>LINE Chat 🎮</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Vazirmatn:wght@300;400;700&display=swap" rel="stylesheet"/>
<style>
:root{--bg:#080b14;--bg2:#0d1220;--bg3:#111827;--sur:#161d2e;--bor:#1e2d4a;--ac:#00d4ff;--ac2:#7c3aed;--ac3:#39ff14;--red:#ff4757;--tx:#e2e8f0;--dim:#64748b;--mut:#334155}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:var(--bg);color:var(--tx);font-family:'Vazirmatn',sans-serif;overflow:hidden}
canvas{position:fixed;inset:0;pointer-events:none;z-index:0}

/* LANG BAR */
.lbar{position:fixed;top:0;left:0;right:0;height:38px;background:rgba(8,11,20,.95);border-bottom:1px solid var(--bor);display:flex;align-items:center;gap:4px;padding:0 10px;z-index:1000;backdrop-filter:blur(10px)}
.lb{background:transparent;border:1px solid var(--bor);color:var(--dim);padding:2px 9px;border-radius:6px;cursor:pointer;font-size:11px;transition:.2s}
.lb:hover,.lb.on{border-color:var(--ac);color:var(--ac);background:rgba(0,212,255,.08)}

/* PROMO */
.promo{position:fixed;top:38px;left:0;right:0;background:linear-gradient(90deg,#0d1220,#1a0533,#0d1220);border-bottom:1px solid var(--ac2);z-index:999;display:flex;align-items:center;gap:10px;padding:7px 20px;justify-content:center}
.promo-t{font-size:13px}.promo-a{background:linear-gradient(135deg,var(--ac2),#c026d3);color:#fff;padding:3px 14px;border-radius:20px;text-decoration:none;font-size:12px;font-weight:700}
.promo-x{background:transparent;border:none;color:var(--dim);cursor:pointer;font-size:16px;margin-right:auto}

/* SCREENS */
.scr{position:fixed;inset:78px 0 0;z-index:10;display:none}
.scr.on{display:flex}

/* AUTH */
#aScr{align-items:center;justify-content:center}
.card{background:var(--sur);border:1px solid var(--bor);border-radius:20px;padding:38px 34px;width:100%;max-width:410px;position:relative;z-index:1;box-shadow:0 0 60px rgba(0,0,0,.6)}
.logo{text-align:center;margin-bottom:26px}
.hex{width:68px;height:68px;background:linear-gradient(135deg,var(--ac),var(--ac2));clip-path:polygon(50% 0%,100% 25%,100% 75%,50% 100%,0% 75%,0% 25%);display:inline-flex;align-items:center;justify-content:center;animation:spin 8s linear infinite}
.hex span{font-family:'Orbitron',monospace;font-size:24px;font-weight:900;color:#fff}
.ltitle{font-family:'Orbitron',monospace;font-size:30px;font-weight:900;letter-spacing:6px;background:linear-gradient(90deg,var(--ac),#fff,var(--ac2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-top:8px}
.lsub{color:var(--dim);font-size:12px;letter-spacing:2px;margin-top:3px}
.tabs{display:flex;background:var(--bg2);border-radius:10px;padding:4px;margin-bottom:22px}
.tab{flex:1;background:transparent;border:none;color:var(--dim);padding:8px;border-radius:8px;cursor:pointer;font-family:'Vazirmatn',sans-serif;font-size:14px;font-weight:700;transition:.2s}
.tab.on{background:linear-gradient(135deg,var(--ac2),#c026d3);color:#fff}
.fld{margin-bottom:14px}
.fld label{display:block;font-size:11px;color:var(--dim);margin-bottom:5px;letter-spacing:1px;text-transform:uppercase}
.fld input{width:100%;background:var(--bg2);border:1px solid var(--bor);color:var(--tx);padding:10px 13px;border-radius:8px;font-family:'Vazirmatn',sans-serif;font-size:14px;outline:none;transition:.2s}
.fld input:focus{border-color:var(--ac);box-shadow:0 0 0 3px rgba(0,212,255,.15)}
.err{color:var(--red);font-size:12px;margin-bottom:9px;min-height:17px}
.btnp{width:100%;background:linear-gradient(135deg,var(--ac),var(--ac2));color:#fff;border:none;padding:12px;border-radius:10px;font-family:'Orbitron',monospace;font-size:12px;font-weight:700;letter-spacing:2px;cursor:pointer;transition:.2s}
.btnp:hover{transform:translateY(-2px);box-shadow:0 0 30px rgba(0,212,255,.4)}
.afoot{text-align:center;margin-top:18px;font-size:12px;color:var(--dim)}
.afoot strong{color:var(--ac)}

/* CHAT */
#cScr{flex-direction:row}
.side{width:250px;background:var(--sur);border-left:1px solid var(--bor);display:flex;flex-direction:column;padding:14px;gap:10px;overflow-y:auto;flex-shrink:0}
.slogo{display:flex;align-items:center;gap:8px;font-family:'Orbitron',monospace;font-size:14px;font-weight:900;letter-spacing:3px;color:var(--ac);padding-bottom:10px;border-bottom:1px solid var(--bor)}
.shex{width:30px;height:30px;background:linear-gradient(135deg,var(--ac),var(--ac2));clip-path:polygon(50% 0%,100% 25%,100% 75%,50% 100%,0% 75%,0% 25%);display:inline-flex;align-items:center;justify-content:center}
.shex span{font-family:'Orbitron',monospace;font-size:11px;font-weight:900;color:#fff}
.pcard{border-radius:12px;background:linear-gradient(135deg,rgba(124,58,237,.2),rgba(0,212,255,.1));border:1px solid rgba(124,58,237,.4);padding:14px;text-align:center}
.pcard h3{font-family:'Orbitron',monospace;font-size:11px;color:var(--ac);letter-spacing:2px;margin-bottom:5px}
.pcard p{font-size:10px;color:var(--dim);line-height:1.6;margin-bottom:10px}
.pcbtn{display:inline-block;background:linear-gradient(90deg,var(--ac2),#c026d3);color:#fff;text-decoration:none;padding:5px 16px;border-radius:20px;font-size:11px;font-weight:700}
.slbl{font-size:10px;letter-spacing:2px;text-transform:uppercase;color:var(--mut);padding:6px 0 3px}
.ulist{list-style:none;flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:3px}
.ui{display:flex;align-items:center;gap:7px;padding:7px 9px;border-radius:8px;background:var(--bg2);font-size:12px}
.uav{width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:#fff;flex-shrink:0}
.udot{width:7px;height:7px;border-radius:50%;background:var(--ac3);margin-right:auto;box-shadow:0 0 8px var(--ac3)}
.btnlo{background:transparent;border:1px solid var(--bor);color:var(--dim);padding:8px;border-radius:8px;cursor:pointer;font-family:'Vazirmatn',sans-serif;font-size:12px;transition:.2s;margin-top:auto}
.btnlo:hover{border-color:var(--red);color:var(--red)}
.cmain{flex:1;display:flex;flex-direction:column;overflow:hidden}
.chdr{background:var(--sur);border-bottom:1px solid var(--bor);padding:11px 18px;display:flex;align-items:center;justify-content:space-between;flex-shrink:0}
.chl{display:flex;align-items:center;gap:10px}
.hdot{width:9px;height:9px;border-radius:50%;background:var(--ac3);box-shadow:0 0 8px var(--ac3);animation:pulse 2s infinite}
.chdr h2{font-family:'Orbitron',monospace;font-size:13px;letter-spacing:2px;color:var(--ac)}
.obadge{font-size:11px;color:var(--dim);display:block}
.cusr{font-size:12px;color:var(--ac);font-family:'Orbitron',monospace}
.msgs{flex:1;overflow-y:auto;padding:18px;display:flex;flex-direction:column;gap:10px;scroll-behavior:smooth}
.msgs::-webkit-scrollbar{width:3px}
.msgs::-webkit-scrollbar-thumb{background:var(--bor);border-radius:2px}
.msg{display:flex;gap:9px;max-width:78%;animation:mslide .25s ease}
.msg.me{flex-direction:row-reverse;align-self:flex-end}
.mav{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;color:#fff;flex-shrink:0;border:2px solid rgba(255,255,255,.1)}
.mmeta{font-size:10px;color:var(--dim);margin-bottom:3px;display:flex;gap:7px;align-items:center}
.msg.me .mmeta{flex-direction:row-reverse}
.mname{font-weight:700;color:var(--tx);font-size:11px}
.mtime{color:var(--mut);font-size:10px}
.mbub{background:var(--sur);border:1px solid var(--bor);border-radius:12px 12px 12px 3px;padding:9px 13px;font-size:13px;line-height:1.6;word-break:break-word}
.msg.me .mbub{background:linear-gradient(135deg,rgba(0,212,255,.13),rgba(124,58,237,.13));border-color:rgba(0,212,255,.28);border-radius:12px 12px 3px 12px}
.msys{text-align:center;font-size:11px;color:var(--mut);padding:3px 14px;background:var(--bg2);border-radius:20px;align-self:center;max-width:80%;font-style:italic}
.tbar{padding:5px 18px;font-size:11px;color:var(--dim);font-style:italic;min-height:22px}
.tbar.h{opacity:0}
.iarea{background:var(--sur);border-top:1px solid var(--bor);padding:11px 14px;display:flex;gap:9px;align-items:center;flex-shrink:0}
.iarea input{flex:1;background:var(--bg2);border:1px solid var(--bor);color:var(--tx);padding:9px 15px;border-radius:24px;font-family:'Vazirmatn',sans-serif;font-size:13px;outline:none;transition:.2s}
.iarea input:focus{border-color:var(--ac);box-shadow:0 0 0 3px rgba(0,212,255,.1)}
.bsnd{width:42px;height:42px;border-radius:50%;background:linear-gradient(135deg,var(--ac),var(--ac2));border:none;color:#fff;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0;transition:.2s;font-size:18px}
.bsnd:hover{transform:scale(1.1);box-shadow:0 0 20px rgba(0,212,255,.5)}
.hid{display:none!important}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
@keyframes mslide{from{opacity:0;transform:translateX(14px)}to{opacity:1;transform:none}}
@keyframes fi{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.scr.on{animation:fi .3s ease}
@media(max-width:600px){.side{display:none}}
</style>
</head>
<body>
<canvas id="cv"></canvas>

<!-- LANG BAR -->
<div class="lbar">
  <button class="lb on" data-lang="fa">🇮🇷 فارسی</button>
  <button class="lb" data-lang="en">🇬🇧 English</button>
  <button class="lb" data-lang="ar">🇸🇦 عربی</button>
  <button class="lb" data-lang="tr">🇹🇷 Türkçe</button>
  <button class="lb" data-lang="ru">🇷🇺 Русский</button>
  <button class="lb" data-lang="de">🇩🇪 Deutsch</button>
  <button class="lb" data-lang="zh">🇨🇳 中文</button>
</div>

<!-- PROMO -->
<div class="promo" id="promo">
  <span style="font-size:18px;animation:pulse 2s infinite">⚡</span>
  <span class="promo-t" data-i18n="promo">به گروه لاین بپیوند — بزرگترین جامعه گیمری</span>
  <a href="#" class="promo-a" data-i18n="joinline">عضویت در لاین</a>
  <button class="promo-x" onclick="this.closest('.promo').style.display='none'">✕</button>
</div>

<!-- AUTH SCREEN -->
<div class="scr on" id="aScr">
  <div class="card">
    <div class="logo">
      <div class="hex"><span>L</span></div>
      <div class="ltitle">LINE</div>
      <div class="lsub" data-i18n="sub">Gaming Community Chat</div>
    </div>
    <div class="tabs">
      <button class="tab on" id="tL" onclick="stab('L')" data-i18n="login">ورود</button>
      <button class="tab" id="tR" onclick="stab('R')" data-i18n="register">ثبت‌نام</button>
    </div>
    <!-- Login -->
    <div id="fL">
      <div class="fld"><label data-i18n="username">نام کاربری</label><input id="lu" data-i18n-p="uph"/></div>
      <div class="fld"><label data-i18n="password">رمز عبور</label><input id="lp" type="password" data-i18n-p="pph"/></div>
      <div class="err" id="le"></div>
      <button class="btnp" onclick="doLogin()" data-i18n="loginbtn">🎮 ورود به چت</button>
    </div>
    <!-- Register -->
    <div id="fR" class="hid">
      <div class="fld"><label data-i18n="username">نام کاربری</label><input id="ru" data-i18n-p="uph"/></div>
      <div class="fld"><label data-i18n="dispname">اسم نمایشی</label><input id="rd" data-i18n-p="dph"/></div>
      <div class="fld"><label data-i18n="password">رمز عبور</label><input id="rp" type="password" data-i18n-p="pph"/></div>
      <div class="err" id="re"></div>
      <button class="btnp" onclick="doReg()" data-i18n="regbtn">⚡ ساخت اکانت</button>
    </div>
    <div class="afoot">💎 <span data-i18n="pwdby">Powered by <strong>LINE Community</strong></span></div>
  </div>
</div>

<!-- CHAT SCREEN -->
<div class="scr" id="cScr">
  <main class="cmain">
    <header class="chdr">
      <div class="chl">
        <div class="hdot"></div>
        <div>
          <h2 data-i18n="gchat">چت عمومی</h2>
          <span class="obadge" id="ocnt">0 <span data-i18n="online">آنلاین</span></span>
        </div>
      </div>
      <span class="cusr" id="cusr"></span>
    </header>
    <div class="msgs" id="msgs"></div>
    <div class="tbar h" id="tbar"></div>
    <div class="iarea">
      <input id="mi" data-i18n-p="typemsg" maxlength="1000" onkeydown="hkey(event)" oninput="styping()"/>
      <button class="bsnd" onclick="sendMsg()">➤</button>
    </div>
  </main>
  <aside class="side">
    <div class="slogo"><div class="shex"><span>L</span></div>LINE</div>
    <div class="pcard">
      <div style="font-size:26px;margin-bottom:7px;animation:pulse 2s infinite">⚡</div>
      <h3 data-i18n="linegroup">گروه لاین</h3>
      <p data-i18n="linedesc">بزرگترین جامعه گیمری<br>تورنمنت، رویداد، دوستی</p>
      <a href="#" class="pcbtn" data-i18n="joinnow">عضو شو</a>
    </div>
    <div class="slbl" data-i18n="online2">آنلاین</div>
    <ul class="ulist" id="ulist"></ul>
    <button class="btnlo" onclick="doLogout()" data-i18n="logout">🚪 خروج</button>
  </aside>
</div>

<script>
// ── i18n ─────────────────────────────────────────────────────────────────────
const TR={
  fa:{dir:"rtl",sub:"چت جامعه گیمری",login:"ورود",register:"ثبت‌نام",username:"نام کاربری",password:"رمز عبور",dispname:"اسم نمایشی",uph:"نام کاربری...",pph:"رمز عبور...",dph:"اسم نمایشی...",loginbtn:"🎮 ورود به چت",regbtn:"⚡ ساخت اکانت",pwdby:"ساخته شده توسط LINE Community",promo:"به گروه لاین بپیوند — بزرگترین جامعه گیمری ایران",joinline:"عضویت در لاین",gchat:"چت عمومی",online:"آنلاین",online2:"آنلاین",typemsg:"پیامت رو بنویس...",logout:"🚪 خروج",linegroup:"گروه لاین",linedesc:"بزرگترین جامعه گیمری — تورنمنت، رویداد، دوستی",joinnow:"عضو شو",etaken:"این نام کاربری قبلاً گرفته شده",enotfound:"کاربر پیدا نشد",ewrongpw:"رمز عبور اشتباهه",efill:"همه فیلدها رو پر کن",typing:"داره تایپ می‌کنه..."},
  en:{dir:"ltr",sub:"Gaming Community Chat",login:"Login",register:"Register",username:"Username",password:"Password",dispname:"Display Name",uph:"Enter username...",pph:"Enter password...",dph:"Display name...",loginbtn:"🎮 Enter Chat",regbtn:"⚡ Create Account",pwdby:"Powered by LINE Community",promo:"Join the LINE group — Biggest gaming community",joinline:"Join LINE",gchat:"Global Chat",online:"Online",online2:"Online",typemsg:"Type a message...",logout:"🚪 Logout",linegroup:"LINE Group",linedesc:"Biggest gaming community — Tournaments, events, friends",joinnow:"Join Now",etaken:"Username already taken",enotfound:"User not found",ewrongpw:"Wrong password",efill:"Fill all fields",typing:"is typing..."},
  ar:{dir:"rtl",sub:"دردشة مجتمع الألعاب",login:"دخول",register:"تسجيل",username:"اسم المستخدم",password:"كلمة المرور",dispname:"الاسم المعروض",uph:"اسم المستخدم...",pph:"كلمة المرور...",dph:"الاسم المعروض...",loginbtn:"🎮 ادخل",regbtn:"⚡ إنشاء حساب",pwdby:"مدعوم من LINE",promo:"انضم إلى مجموعة LINE",joinline:"انضم",gchat:"الدردشة العامة",online:"متصل",online2:"متصل",typemsg:"اكتب رسالتك...",logout:"🚪 خروج",linegroup:"مجموعة LINE",linedesc:"أكبر مجتمع ألعاب",joinnow:"انضم",etaken:"الاسم مأخوذ",enotfound:"المستخدم غير موجود",ewrongpw:"خطأ في كلمة المرور",efill:"يرجى ملء جميع الحقول",typing:"يكتب..."},
  tr:{dir:"ltr",sub:"Oyun Topluluğu Sohbeti",login:"Giriş",register:"Kayıt",username:"Kullanıcı Adı",password:"Şifre",dispname:"Görünen Ad",uph:"Kullanıcı adı...",pph:"Şifre...",dph:"Görünen ad...",loginbtn:"🎮 Giriş",regbtn:"⚡ Hesap Oluştur",pwdby:"LINE Community",promo:"LINE grubuna katıl",joinline:"Katıl",gchat:"Genel Sohbet",online:"Çevrimiçi",online2:"Çevrimiçi",typemsg:"Mesaj yaz...",logout:"🚪 Çıkış",linegroup:"LINE Grubu",linedesc:"En büyük oyun topluluğu",joinnow:"Katıl",etaken:"Kullanıcı adı alınmış",enotfound:"Kullanıcı bulunamadı",ewrongpw:"Yanlış şifre",efill:"Tüm alanları doldurun",typing:"yazıyor..."},
  ru:{dir:"ltr",sub:"Чат игрового сообщества",login:"Войти",register:"Регистрация",username:"Имя",password:"Пароль",dispname:"Отображаемое имя",uph:"Имя пользователя...",pph:"Пароль...",dph:"Отображаемое имя...",loginbtn:"🎮 Войти",regbtn:"⚡ Создать аккаунт",pwdby:"LINE Community",promo:"Вступи в группу LINE",joinline:"Вступить",gchat:"Общий чат",online:"в сети",online2:"В сети",typemsg:"Введите сообщение...",logout:"🚪 Выйти",linegroup:"Группа LINE",linedesc:"Крупнейшее игровое сообщество",joinnow:"Вступить",etaken:"Имя занято",enotfound:"Пользователь не найден",ewrongpw:"Неверный пароль",efill:"Заполните все поля",typing:"печатает..."},
  de:{dir:"ltr",sub:"Gaming Community Chat",login:"Anmelden",register:"Registrieren",username:"Benutzername",password:"Passwort",dispname:"Anzeigename",uph:"Benutzername...",pph:"Passwort...",dph:"Anzeigename...",loginbtn:"🎮 Chat betreten",regbtn:"⚡ Konto erstellen",pwdby:"LINE Community",promo:"Tritt der LINE-Gruppe bei",joinline:"Beitreten",gchat:"Globaler Chat",online:"Online",online2:"Online",typemsg:"Nachricht...",logout:"🚪 Abmelden",linegroup:"LINE Gruppe",linedesc:"Größte Gaming-Community",joinnow:"Beitreten",etaken:"Name vergeben",enotfound:"Nicht gefunden",ewrongpw:"Falsches Passwort",efill:"Alle Felder ausfüllen",typing:"tippt..."},
  zh:{dir:"ltr",sub:"游戏社区聊天",login:"登录",register:"注册",username:"用户名",password:"密码",dispname:"显示名称",uph:"用户名...",pph:"密码...",dph:"显示名称...",loginbtn:"🎮 进入聊天",regbtn:"⚡ 创建账号",pwdby:"LINE Community",promo:"加入 LINE 群组",joinline:"加入",gchat:"全局聊天",online:"在线",online2:"在线",typemsg:"输入消息...",logout:"🚪 退出",linegroup:"LINE 群组",linedesc:"最大的游戏社区",joinnow:"立即加入",etaken:"用户名已被占用",enotfound:"用户未找到",ewrongpw:"密码错误",efill:"请填写所有字段",typing:"正在输入..."}
};
let lang=localStorage.getItem("ll")||"fa";
function t(k){return(TR[lang]||TR.fa)[k]||k}
function applyLang(l){
  lang=l;localStorage.setItem("ll",l);
  const r=TR[l]||TR.fa;
  document.documentElement.lang=l;document.documentElement.dir=r.dir;
  document.querySelectorAll("[data-i18n]").forEach(e=>{const k=e.getAttribute("data-i18n");if(r[k])e.textContent=r[k]});
  document.querySelectorAll("[data-i18n-p]").forEach(e=>{const k=e.getAttribute("data-i18n-p");if(r[k])e.placeholder=r[k]});
  document.querySelectorAll(".lb").forEach(b=>b.classList.toggle("on",b.dataset.lang===l));
}
document.querySelectorAll(".lb").forEach(b=>b.addEventListener("click",()=>applyLang(b.dataset.lang)));
applyLang(lang);

// ── Particles ────────────────────────────────────────────────────────────────
(function(){
  const c=document.getElementById("cv"),x=c.getContext("2d");
  let W,H,P=[];
  const COL=["#00d4ff","#7c3aed","#39ff14","#ff6b35","#ffd700"];
  function rs(){W=c.width=innerWidth;H=c.height=innerHeight}
  function init(){P=[];for(let i=0;i<55;i++)P.push({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.4,vy:(Math.random()-.5)*.4,r:Math.random()*2+1,col:COL[Math.floor(Math.random()*5)],a:Math.random()*.5+.3})}
  function draw(){
    x.clearRect(0,0,W,H);
    for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const dx=P[i].x-P[j].x,dy=P[i].y-P[j].y,d=Math.sqrt(dx*dx+dy*dy);if(d<110){x.beginPath();x.strokeStyle=`rgba(0,212,255,${(1-d/110)*.12})`;x.lineWidth=.5;x.moveTo(P[i].x,P[i].y);x.lineTo(P[j].x,P[j].y);x.stroke()}}
    P.forEach(p=>{x.beginPath();x.arc(p.x,p.y,p.r,0,Math.PI*2);x.fillStyle=p.col;x.globalAlpha=p.a;x.fill();x.globalAlpha=1;p.x+=p.vx;p.y+=p.vy;if(p.x<0)p.x=W;if(p.x>W)p.x=0;if(p.y<0)p.y=H;if(p.y>H)p.y=0});
    requestAnimationFrame(draw);
  }
  window.addEventListener("resize",()=>{rs();init()});rs();init();draw();
})();

// ── WebSocket & Chat ──────────────────────────────────────────────────────────
const WS_URL=`ws://${location.hostname}:8765`;
let ws=null,sess=null,tTimer=null,tThrottle=false;

function conn(){
  ws=new WebSocket(WS_URL);
  ws.onopen=()=>console.log("WS ok");
  ws.onmessage=e=>handle(JSON.parse(e.data));
  ws.onclose=()=>setTimeout(conn,3000);
  ws.onerror=e=>console.error(e);
}
function send(o){if(ws&&ws.readyState===1)ws.send(JSON.stringify(o))}

function handle(m){
  if(m.type==="register_result"){
    if(m.ok){stab("L");document.getElementById("lu").value=document.getElementById("ru").value;toast("✅ "+t("register")+" OK!")}
    else setErr("re",t("etaken"));
  }
  else if(m.type==="login_result"){
    if(m.ok){sess=m.user;document.getElementById("cusr").textContent=sess.display_name;show("cScr")}
    else setErr("le",m.msg==="USER_NOT_FOUND"?t("enotfound"):t("ewrongpw"));
  }
  else if(m.type==="history"){clrMsgs();m.messages.forEach(appendMsg);scrollBot()}
  else if(m.type==="chat"){appendMsg(m);scrollBot();if(m.username!==sess?.username)beep()}
  else if(m.type==="system"){appendSys(m.text);scrollBot()}
  else if(m.type==="user_list"){renderUsers(m.users);document.getElementById("ocnt").innerHTML=`${m.users.length} <span data-i18n="online">${t("online")}</span>`}
  else if(m.type==="typing"){showTyping(m.display_name)}
}

function doLogin(){
  const u=document.getElementById("lu").value.trim(),p=document.getElementById("lp").value;
  if(!u||!p){setErr("le",t("efill"));return}send({type:"login",username:u,password:p});
}
function doReg(){
  const u=document.getElementById("ru").value.trim(),d=document.getElementById("rd").value.trim(),p=document.getElementById("rp").value;
  if(!u||!p){setErr("re",t("efill"));return}send({type:"register",username:u,password:p,display_name:d||u});
}
function doLogout(){sess=null;ws.close();ws=null;clrMsgs();show("aScr");setTimeout(conn,500)}
function sendMsg(){
  const i=document.getElementById("mi"),tx=i.value.trim();
  if(!tx||!sess)return;send({type:"chat",text:tx});i.value="";
}
function hkey(e){if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();sendMsg()}}
function styping(){if(tThrottle)return;tThrottle=true;send({type:"typing"});setTimeout(()=>{tThrottle=false},2000)}
function showTyping(n){const b=document.getElementById("tbar");b.textContent=`${n} ${t("typing")}`;b.classList.remove("h");clearTimeout(tTimer);tTimer=setTimeout(()=>b.classList.add("h"),3000)}

function appendMsg(m){
  const c=document.getElementById("msgs"),me=m.username===sess?.username;
  const init=(m.display_name||m.username||"?")[0].toUpperCase();
  const time=new Date(m.ts).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"});
  const d=document.createElement("div");d.className=`msg${me?" me":""}`;
  d.innerHTML=`<div class="mav" style="background:${m.avatar_color}">${init}</div><div><div class="mmeta"><span class="mname">${esc(m.display_name)}</span><span class="mtime">${time}</span></div><div class="mbub">${esc(m.text)}</div></div>`;
  c.appendChild(d);
}
function appendSys(tx){const c=document.getElementById("msgs"),d=document.createElement("div");d.className="msys";d.textContent=tx;c.appendChild(d)}
function clrMsgs(){document.getElementById("msgs").innerHTML=""}
function scrollBot(){const m=document.getElementById("msgs");m.scrollTop=m.scrollHeight}
function renderUsers(us){
  const ul=document.getElementById("ulist");ul.innerHTML="";
  us.forEach(u=>{const li=document.createElement("li");li.className="ui";li.innerHTML=`<div class="uav" style="background:${u.avatar_color}">${u.display_name[0].toUpperCase()}</div><span>${esc(u.display_name)}</span><span class="udot"></span>`;ul.appendChild(li)});
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")}
function show(id){document.querySelectorAll(".scr").forEach(s=>s.classList.remove("on"));document.getElementById(id).classList.add("on")}
function stab(t){document.getElementById("fL").classList.toggle("hid",t!=="L");document.getElementById("fR").classList.toggle("hid",t!=="R");document.getElementById("tL").classList.toggle("on",t==="L");document.getElementById("tR").classList.toggle("on",t!=="L")}
function setErr(id,m){document.getElementById(id).textContent=m}
function toast(msg){const t=document.createElement("div");t.style="position:fixed;bottom:28px;left:50%;transform:translateX(-50%);background:#161d2e;border:1px solid #00d4ff;color:#e2e8f0;padding:9px 22px;border-radius:22px;font-size:13px;z-index:9999";t.textContent=msg;document.body.appendChild(t);setTimeout(()=>t.remove(),3000)}
function beep(){try{const c=new(window.AudioContext||window.webkitAudioContext)(),o=c.createOscillator(),g=c.createGain();o.connect(g);g.connect(c.destination);o.frequency.value=880;g.gain.setValueAtTime(.08,c.currentTime);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+.2);o.start();o.stop(c.currentTime+.2)}catch(_){}}

document.getElementById("lp").addEventListener("keydown",e=>{if(e.key==="Enter")doLogin()});
document.getElementById("rp").addEventListener("keydown",e=>{if(e.key==="Enter")doReg()});
conn();
</script>
</body>
</html>"""

# ══════════════════════════════════════════════════════════════════════════════
#  SERVER LOGIC
# ══════════════════════════════════════════════════════════════════════════════
import hashlib, random

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
USERS_FILE    = DATA_DIR / "users.json"
MESSAGES_FILE = DATA_DIR / "messages.json"
connected = {}   # ws -> session dict

def jload(p, d):
    try: return json.loads(p.read_text(encoding="utf-8"))
    except: return d

def jsave(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

def hpw(pw): return hashlib.sha256(pw.encode()).hexdigest()

COLORS = ["#00d4ff","#7c3aed","#39ff14","#ff6b35","#ffd700","#ff69b4","#00bfff"]

def reg(username, password, display_name=None):
    users = jload(USERS_FILE, {})
    if username in users: return {"ok": False, "msg": "USERNAME_TAKEN"}
    users[username] = {"password": hpw(password), "display_name": display_name or username,
                       "avatar_color": random.choice(COLORS)}
    jsave(USERS_FILE, users)
    u = {k:v for k,v in users[username].items() if k!="password"}
    return {"ok": True, "user": u}

def login(username, password):
    users = jload(USERS_FILE, {})
    u = users.get(username)
    if not u: return {"ok": False, "msg": "USER_NOT_FOUND"}
    if u["password"] != hpw(password): return {"ok": False, "msg": "WRONG_PASSWORD"}
    return {"ok": True, "user": {k:v for k,v in u.items() if k!="password"}}

def load_msgs():
    return jload(MESSAGES_FILE, [])[-50:]

def save_msg(m):
    msgs = jload(MESSAGES_FILE, [])
    msgs.append(m)
    jsave(MESSAGES_FILE, msgs[-500:])

async def bcast(payload, excl=None):
    data = json.dumps(payload, ensure_ascii=False)
    for ws in list(connected):
        if ws is excl: continue
        try: await ws.send(data)
        except: connected.pop(ws, None)

async def bcast_users():
    users = [{"username":v["username"],"display_name":v["display_name"],"avatar_color":v["avatar_color"]} for v in connected.values()]
    await bcast({"type":"user_list","users":users})

async def ws_handler(ws):
    sess = None
    try:
        async for raw in ws:
            try: msg = json.loads(raw)
            except: continue
            t = msg.get("type")
            if t == "register":
                r = reg(msg.get("username",""), msg.get("password",""), msg.get("display_name"))
                await ws.send(json.dumps({"type":"register_result",**r}))
            elif t == "login":
                r = login(msg.get("username",""), msg.get("password",""))
                if r["ok"]:
                    sess = {"username":msg["username"],"display_name":r["user"]["display_name"],"avatar_color":r["user"]["avatar_color"]}
                    connected[ws] = sess
                    await ws.send(json.dumps({"type":"history","messages":load_msgs()}))
                    await bcast({"type":"system","text":f"{sess['display_name']} joined 🎮","ts":datetime.now().isoformat()})
                    await bcast_users()
                await ws.send(json.dumps({"type":"login_result",**r}))
            elif t == "chat" and sess:
                text = str(msg.get("text","")).strip()[:1000]
                if not text: continue
                pkt = {"type":"chat","username":sess["username"],"display_name":sess["display_name"],
                       "avatar_color":sess["avatar_color"],"text":text,
                       "ts":datetime.now().isoformat(),"id":str(uuid.uuid4())}
                save_msg(pkt)
                await bcast(pkt)
            elif t == "typing" and sess:
                await bcast({"type":"typing","display_name":sess["display_name"]}, excl=ws)
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if ws in connected:
            info = connected.pop(ws)
            await bcast({"type":"system","text":f"{info['display_name']} left 👋","ts":datetime.now().isoformat()})
            await bcast_users()

async def http_index(request):
    return web.Response(text=HTML, content_type="text/html")

async def main():
    app = web.Application()
    app.router.add_get("/", http_index)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", 8080).start()
    await websockets.serve(ws_handler, "0.0.0.0", 8765)

    print("\n╔══════════════════════════════════════╗")
    print("║   LINE Chat Server  🎮  Running!     ║")
    print("╠══════════════════════════════════════╣")
    print("║  باز کن ← http://localhost:8080      ║")
    print("╚══════════════════════════════════════╝\n")

    # Open browser automatically
    threading.Timer(1.0, lambda: webbrowser.open("http://localhost:8080")).start()

    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())

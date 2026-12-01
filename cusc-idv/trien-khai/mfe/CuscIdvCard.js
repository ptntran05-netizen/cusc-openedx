/*
 * CUSC - Khung "Xac thuc danh tinh (CCCD)" tren trang Ho so (Profile MFE) va trang Tai khoan (Account MFE).
 *
 * - Khong sua giao dien goc cua MFE: chi duoc import 1 dong trong src/index.jsx,
 *   tu chen 1 khung vao trang, o DUOI CUNG phan "Profile information" / "Account information".
 * - Chi hien tren ho so CUA CHINH hoc vien dang dang nhap.
 * - Trang thai lay tu API cua plugin cusc-idv: GET <LMS>/api/cusc-idv/v1/status/
 *     da xac thuc  -> "Da xac thuc", khong co nut gui lai (khong can xac thuc nua)
 *     dang cho     -> "Ho so dang cho duyet"
 *     tu choi      -> ly do + nut "Gui lai"
 *     chua co      -> nut "Xac thuc ngay" (xac thuc truoc khi hoc cung duoc)
 */
import { APP_READY, getConfig, subscribe } from '@edx/frontend-platform';
import { getAuthenticatedHttpClient, getAuthenticatedUser } from '@edx/frontend-platform/auth';

const CARD_ID = 'cusc-idv-card';
// Chen khung o duoi cung phan co tieu de tim thay dau tien (theo thu tu uu tien)
const ANCHORS = [
  /^(profile information|thông tin hồ sơ|thông tin cá nhân)$/i,
  /^(account information|thông tin tài khoản)$/i,
  /^(account settings|cài đặt tài khoản)$/i,
];

let data = null;
let loading = false;
let failedAt = 0;          // loi tai trang thai: thu lai sau 15 giay (khong bo cuoc vinh vien)
let routeSince = Date.now();
let lastPath = '';

function currentUser() {
  try { return getAuthenticatedUser(); } catch (e) { return null; }
}

function isOwnPage(user) {
  const path = window.location.pathname;
  const m = path.match(/\/u\/([^/]+)\/?$/);
  if (m) { return decodeURIComponent(m[1]).toLowerCase() === String(user.username).toLowerCase(); }
  return /\/account\/?$/.test(path);
}

// Phan tu dang HIEN tren man hinh (trang Ho so co the ve 2 bo giao dien: man hinh rong / hep, an 1 bo)
function isVisible(node) {
  return !!(node && node.isConnected && node.getClientRects().length > 0);
}

function el(tag, style, text) {
  const e = document.createElement(tag);
  if (style) { e.style.cssText = style; }
  if (text != null) { e.textContent = text; }
  return e;
}

const BTN = 'display:inline-block;padding:10px 18px;border-radius:8px;font-weight:600;font-size:15px;'
  + 'text-decoration:none;';

function buildCard(d) {
  const verifyUrl = `${getConfig().LMS_BASE_URL}/api/cusc-idv/xac-thuc/`;
  const s = d.submission;
  let tone; let badge; let title; let lines = []; let button = null;

  if (d.verified) {
    tone = ['#ecfdf3', '#a7f3c5', '#14532d']; badge = '✅ Đã xác thực'; title = 'Bạn đã xác thực danh tính';
    if (s) {
      lines.push(`${s.ma_ho_so ? `Mã hồ sơ: ${s.ma_ho_so} · ` : ''}Họ tên trên CCCD: ${s.full_name}`);
      lines.push(`Số CCCD: ${s.id_number}${s.reviewed_at ? ` · Duyệt lúc: ${s.reviewed_at}` : ''}`);
    }
    lines.push('Không cần xác thực lại: các khóa học tiếp theo, khi đạt và bấm Cấp chứng chỉ, bạn nhận chứng chỉ ngay.');
    button = { text: 'Xem chi tiết', url: `${verifyUrl}#ho-so`, solid: false };
  } else if (s && s.status === 'pending') {
    tone = ['#eef4fb', '#c4d7ee', '#0a3055']; badge = '⏳ Đang chờ duyệt'; title = 'Hồ sơ xác thực đang chờ duyệt';
    lines.push(`${s.ma_ho_so ? `Mã hồ sơ: ${s.ma_ho_so} · ` : ''}Gửi lúc: ${s.created_at} · CCCD ${s.id_number}`);
    lines.push('Nhân viên CUSC sẽ kiểm tra và cập nhật kết quả.');
    button = { text: 'Xem hồ sơ', url: `${verifyUrl}#ho-so`, solid: false };
  } else if (s && s.status === 'rejected') {
    tone = ['#fef2f2', '#fecaca', '#7f1d1d']; badge = '❌ Chưa được chấp nhận'; title = 'Hồ sơ xác thực chưa được chấp nhận';
    lines.push(`${s.ma_ho_so ? `Mã hồ sơ: ${s.ma_ho_so} · ` : ''}Lý do: ${s.reject_reason || 'Thông tin chưa hợp lệ.'}`);
    button = { text: 'Gửi lại hồ sơ', url: verifyUrl, solid: true };
  } else {
    tone = ['#fffbeb', '#fde68a', '#78350f']; badge = '🪪 Chưa xác thực'; title = 'Xác thực danh tính bằng CCCD';
    lines.push('Cần xác thực để được cấp chứng chỉ. Bạn có thể xác thực ngay bây giờ, trước khi học.');
    lines.push('Chỉ cần làm 1 lần cho mọi khóa học, khoảng 3 phút.');
    button = { text: 'Xác thực ngay', url: verifyUrl, solid: true };
  }

  const card = el('section', 'background:#fff;border:1px solid #e5e7eb;border-radius:10px;'
    + 'box-shadow:0 1px 2px rgba(16,24,40,.05);padding:20px 22px;margin:0 0 24px;'
    + 'font-family:inherit;color:#1f2933;text-align:left;');
  card.id = CARD_ID;
  const head = el('div', 'display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:8px;');
  head.appendChild(el('h3', 'margin:0;font-size:18px;font-weight:700;color:#0b3d91;', title));
  head.appendChild(el('span', `display:inline-block;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600;background:${tone[0]};border:1px solid ${tone[1]};color:${tone[2]};`, badge));
  card.appendChild(head);
  lines.forEach((t) => card.appendChild(el('p', 'margin:4px 0;font-size:14.5px;color:#4b5563;', t)));
  if (button) {
    const a = el('a', button.solid
      ? `${BTN}background:#9D0054;color:#fff;border:2px solid #9D0054;margin-top:12px;`
      : `${BTN}background:#fff;color:#0b3d91;border:2px solid #0b3d91;margin-top:12px;`, button.text);
    a.href = button.url;
    card.appendChild(a);
  }
  return card;
}

function findAnchor() {
  // Tim chu "Profile information" (the bat ky: h2, div, span...), lay khoi bao ngoai lon nhat chi chua dong chu do
  for (let k = 0; k < ANCHORS.length; k += 1) {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let node = walker.nextNode();
    while (node) {
      const text = (node.nodeValue || '').trim();
      if (text && ANCHORS[k].test(text) && isVisible(node.parentElement)
          && !node.parentElement.closest(`#${CARD_ID}`)) {
        let el = node.parentElement;
        while (el.parentElement && el.parentElement !== document.body
               && (el.parentElement.textContent || '').trim() === text) {
          el = el.parentElement;
        }
        return el;
      }
      node = walker.nextNode();
    }
  }
  return null;
}

function insertCard(card) {
  // Dat khung o DUOI CUNG phan "Profile information" (sau cac o thong tin), cung be rong voi cac o
  const anchor = findAnchor();
  if (anchor && anchor.parentNode) {
    card.style.marginTop = '28px';
    anchor.parentNode.appendChild(card);
    return true;
  }
  if (Date.now() - routeSince < 10000) { return false; }   // trang chua hien xong: doi them
  const main = document.querySelector('main, [role="main"], #main-content');
  if (main) { main.appendChild(card); return true; }       // khong tim thay: dat cuoi trang
  return false;
}

function check() {
  if (window.location.pathname !== lastPath) { lastPath = window.location.pathname; routeSince = Date.now(); }
  const user = currentUser();
  const existing = document.getElementById(CARD_ID);
  if (!user || !isOwnPage(user)) { if (existing) { existing.remove(); } return; }
  if (existing && isVisible(existing)) { return; }       // dang hien dung cho
  if (existing) { existing.remove(); }                    // nam trong phan dang bi an -> dat lai
  if (!data) {
    if (loading || Date.now() - failedAt < 15000) { return; }
    loading = true;
    getAuthenticatedHttpClient()
      .get(`${getConfig().LMS_BASE_URL}/api/cusc-idv/v1/status/`)
      .then(({ data: d }) => { data = d; })
      .catch((err) => { failedAt = Date.now(); console.warn('CUSC IDV: khong tai duoc trang thai xac thuc, thu lai sau 15 giay', err); }) // eslint-disable-line no-console
      .finally(() => { loading = false; check(); });
    return;
  }
  insertCard(buildCard(data));
}

let queued = false;
function schedule() {
  if (queued) { return; }
  queued = true;
  window.requestAnimationFrame(() => { queued = false; check(); });
}

subscribe(APP_READY, () => {
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  window.addEventListener('resize', schedule);
  setInterval(schedule, 1000);
  schedule();
});

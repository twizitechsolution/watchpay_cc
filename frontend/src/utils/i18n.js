// Complete Bilingual i18n dictionary for WatchPay Merchant Portal
// Default language: Chinese ('zh'). Toggle 'EN' switches entire site to English.

export const TRANSLATIONS = {
  zh: {
    brand: '万付通',
    brandBadge: '万',
    brandTitle: '万付通 | 聚合支付网关平台',
    merchantPortal: '商户管理后台',
    merchantClient: '商户客户端',
    clientProfile: '商户资料',
    signInTitle: '登录商户控制台',
    signInSubtitle: '请输入您的商户账号和密码以访问支付后台。',
    username: '用户名',
    password: '密码',
    usernamePlaceholder: '请输入商户用户名',
    passwordPlaceholder: '请输入密码',
    signIn: '立即登录',
    signingIn: '登录中...',
    logout: '退出登录',
    secureGateway: '安全加密的聚合支付通道',

    // 2FA
    twoFactorSetupTitle: '设置双重验证 (2FA)',
    twoFactorSetupSubtitle: '首次登录必须绑定谷歌身份验证器动态口令。',
    twoFactorVerifyTitle: '双重身份验证',
    twoFactorVerifySubtitle: '请输入身份验证器中显示的 6 位动态验证码。',
    scanQr: '使用验证器扫描下方二维码，或手动输入密钥：',
    secretKey: '密钥',
    otpLabel: '6 位验证码',
    verifyAndContinue: '验证并进入后台',
    backToLogin: '返回登录',

    // Navigation
    navDashboard: '数据总览',
    navDeposits: '代收记录',
    navWithdrawals: '代付记录',
    navWithdraw: '申请提现',
    navKeys: 'API 密钥',
    navGuide: '接入文档',
    navSecurity: '安全设置',

    // Profile Dropdown
    profileTitle: '商户资料',
    profileMerchantId: '商户编号',
    profileEmail: '绑定邮箱',
    profileRole: '账户类型',
    profileRoleValue: '商户客户端',
  },
  en: {
    brand: 'WATCHPAY',
    brandBadge: 'W',
    brandTitle: 'WatchPay | Payment Gateway Platform',
    merchantPortal: 'Merchant Portal',
    merchantClient: 'MERCHANT CLIENT',
    clientProfile: 'CLIENT PROFILE',
    signInTitle: 'Merchant Sign In',
    signInSubtitle: 'Enter your merchant credentials to access the payment dashboard.',
    username: 'Username',
    password: 'Password',
    usernamePlaceholder: 'Enter merchant username',
    passwordPlaceholder: 'Enter password',
    signIn: 'Sign In',
    signingIn: 'Signing in...',
    logout: 'Sign Out',
    secureGateway: 'Encrypted Aggregated Payment Gateway',

    // 2FA
    twoFactorSetupTitle: 'Setup Two-Factor Auth (2FA)',
    twoFactorSetupSubtitle: 'First-time login requires binding Google Authenticator or Authy.',
    twoFactorVerifyTitle: 'Two-Factor Verification',
    twoFactorVerifySubtitle: 'Enter the 6-digit code from your authenticator app.',
    scanQr: 'Scan this QR code with your authenticator app, or enter the key manually:',
    secretKey: 'Secret Key',
    otpLabel: '6-Digit OTP Code',
    verifyAndContinue: 'Verify & Continue',
    backToLogin: 'Back to Login',

    // Navigation
    navDashboard: 'Dashboard',
    navDeposits: 'Deposit History',
    navWithdrawals: 'Withdrawal History',
    navWithdraw: 'Withdraw Funds',
    navKeys: 'API Keys',
    navGuide: 'Integration Guide',
    navSecurity: 'Security Settings',

    // Profile Dropdown
    profileTitle: 'Profile',
    profileMerchantId: 'Merchant ID',
    profileEmail: 'Email',
    profileRole: 'Account Type',
    profileRoleValue: 'Merchant Client',
  },
};

// Exact English -> Chinese map for ALL merchant portal headings, labels, buttons, statuses, placeholders & descriptions
export const ZH_MAP = {
  // Navigation & Common
  'Dashboard': '数据总览',
  'Deposit History': '代收记录',
  'Withdrawal History': '代付记录',
  'Withdraw Funds': '申请提现',
  'API Keys': 'API 密钥',
  'API Integration Keys': 'API 密钥管理',
  'Integration Guide': '接入文档',
  'Developer Integration Guide': '开发者接入文档',
  'Security Settings': '安全设置',
  'Security & Authenticator Settings': '安全与身份验证器设置',
  'Manage your account login credentials and Google Authenticator 2FA settings.': '管理您的账户登录密码与谷歌身份验证器 (2FA) 安全设置。',

  // Security Settings
  'Google 2FA Status': '谷歌双重验证状态',
  'Mandatory Google Authenticator security is enabled on this account.': '此账户已强制开启谷歌身份验证器安全保护。',
  'ACTIVE & SECURE': '已激活 · 安全',
  'Change Account Password': '修改登录密码',
  'Current Password': '当前密码',
  'New Password': '新密码',
  'Confirm New Password': '确认新密码',
  'CONFIRM NEW PASSWORD': '确认新密码',
  'Google Authenticator Code': '谷歌验证码',
  'GOOGLE AUTHENTICATOR CODE': '谷歌验证码',
  'Update Account Password': '更新账户密码',
  'Enter your current password': '请输入当前密码',
  'New strong password': '请输入强新密码',
  'Confirm new password': '请再次输入新密码',

  // Dashboard KPIs & Charts
  'Wallet Balance': '可用余额',
  'Available Wallet Balance': '可用钱包余额',
  'Available for Payouts': '可用于代付提现',
  'Pending Balance': '处理中余额',
  'Held in transaction queue': '交易队列处理中',
  "Today's Deposits": '今日代收金额',
  'Successful collect orders': '今日成功收款订单',
  "Today's Payouts": '今日代付金额',
  'Settled payout requests': '今日已完成代付',
  'Collect Success Rate': '代收成功率',
  'High volume processed': '通道运行稳定',
  'Deposit Volume Graph': '代收交易趋势',
  'Last 7 Days (Volume)': '近 7 天交易量',
  'Recent Deposit Transactions': '最近代收订单',
  'View All': '查看全部',
  'No deposits recorded yet.': '暂无代收记录。',

  // Test WatchPay Card
  'WatchPay Test': '通道测试',
  'Test WatchPay Integration': '测试 WatchPay 通道集成',
  'Verify your end-to-end payment gateway setup instantly. Generates a simulated checkout order to test real-time wallet credits.': '立即验证端到端支付网关配置。生成模拟收银台订单以测试实时钱包入账。',
  'Generate Test Payment Link': '生成测试支付链接',
  'Open WatchPay Payment Page →': '打开 WatchPay 支付页面 →',
  'Open RSPay Payment Page →': '打开 WatchPay 支付页面 →',
  'Open Simulator Cashier': '打开模拟收银台',
  'UPI Simulated Cashier Page Available': 'UPI 模拟收银台已就绪',
  'This collect order is pending. You can click the sandbox link to simulate customer UTR entering and callback.': '此代收订单待支付。您可以点击沙盒链接模拟客户填写 UTR 及回调通知。',
  'Status: ⏳ Waiting for payment...': '状态：⏳ 等待支付中...',
  'Status: ⏳ Test link expired.': '状态：⏳ 测试链接已过期。',
  'Status: ❌ Payment failed/cancelled.': '状态：❌ 支付失败或已取消。',
  'Status: ✅ Payment received!': '状态：✅ 已收到付款！',
  'ORDER ID:': '订单号：',

  // Deposits / Withdrawals Filters & Tables
  'Search Parameters': '筛选条件',
  'ALL STATUS': '全部状态',
  'All Statuses': '全部状态',
  'Start Date': '开始日期',
  'End Date': '结束日期',
  'Min Amount (INR)': '最小金额 (INR)',
  'Max Amount (INR)': '最大金额 (INR)',
  'Min': '最小',
  'Max': '最大',
  'Amount (INR)': '金额 (INR)',
  'Amount': '金额',
  'Billing Amount': '订单金额',
  'Billing details': '账单详情',
  'Received Amount': '实付金额',
  'Received': '已收到',
  'Net Credit': '实际入账',
  'Fee': '手续费',
  'Surcharge Fee': '代付手续费',
  'Total Wallet Debit': '钱包总扣除',
  'Payout Disbursed': '代付金额',
  'Currency': '币种',
  'INR': '卢比',
  'Order ID': '订单号',
  'Platform Order ID': '平台订单号',
  'Merchant Order ID': '商户订单号',
  'Platform Payout ID': '平台代付单号',
  'Merchant Payout ID': '商户代付单号',
  'Platform Status': '平台状态',
  'Status': '状态',
  'Action': '操作',
  'Actions': '操作',
  'Created At': '创建时间',
  'Date & Time': '日期时间',
  'User': '付款人',
  'Username': '用户名',
  'Customer name': '客户姓名',
  'Payee Name': '收款人姓名',
  'Beneficiary Real Name': '收款人真实姓名',
  'Account number': '银行账号',
  'Bank Account Number': '银行账号',
  'IFSC Code': 'IFSC 代码',
  'IFSC Routing Code': 'IFSC 路由代码',
  'UTR': 'UTR 参考号',
  'UTR Serial Number': 'UTR 流水号',
  'Transaction UTR': '交易 UTR 号',
  'Order Metadata': '订单扩展信息',
  'Raw Callback Inbound Log': '原始回调日志',
  'No deposit orders found.': '未找到代收订单记录。',
  'No withdrawal records found.': '未找到代付提现记录。',
  'Search': '搜索',
  'Filter': '筛选',
  'Reset': '重置',
  'Refresh': '刷新',
  'Clear': '清空',
  'Close': '关闭',
  'Cancel': '取消',
  'Copy': '复制',
  'Copy Template': '复制模板',

  // Withdraw Funds
  'Request Bank Settlement': '申请银行代付结算',
  'Submit bank details to withdraw available wallet funds. Transactions are processed instantly through IMPS/NEFT via upstream channels.': '提交银行卡信息以提取可用钱包余额，系统将通过上游 IMPS/NEFT 通道即时处理结算。',
  'Process Payout Request': '提交代付申请',
  'Withdrawal Amount (INR)': '提现金额 (INR)',
  'Submit': '提交',

  // API Keys
  'Use these credentials to authenticate public API payments on your web servers. Keep the api_secret strictly confidential.': '使用以下凭证在您的服务器中验证开放 API 支付请求，请务必妥善保管密钥，切勿泄露。',
  'X-Api-Key': '接口密钥',
  'X-API-KEY': '接口密钥',
  'X-Api-Secret': '签名密钥',
  'X-API-SECRET': '签名密钥',
  'Reveal': '显示',
  'Hide': '隐藏',
  'Regenerate Secret': '重置密钥',
  'Regenerate Gateway Secret': '重置网关密钥',
  'Are you absolutely sure?': '您确定要重置密钥吗？',
  'Confirm Regenerate': '确认重置',
  'This will invalidate your current api_secret. Outgoing website integrations will fail immediately until updated.': '重置后当前 API 密钥将立即失效，您的外部网站对接需更新密钥后方可恢复。',
  'Regenerating the API Secret will break active integrations. All new signed requests made using the old secret will be rejected by the WatchPay engine.': '重置 API 密钥将导致现有对接中断，使用旧密钥的所有签名请求都会被万付通引擎拒绝。',

  // Integration Guide & tabs
  'Integrate the WatchPay gateway public API. Generate SHA256 signatures for security and pass API headers on each outbound transaction.': '接入万付通开放接口。请使用 SHA256 生成请求签名，并在每次请求头中携带您的接口凭证。',
  'Python': '派森接口',
  'Curl': '命令行请求',
  'Node.Js': '节点脚本',
  'PHP': '网页后端',
  'Withdrawal Amount (INR)': '提现金额 (卢比)',
  'Amount (INR)': '金额 (卢比)',
  'Min Amount (INR)': '最小金额 (卢比)',
  'Max Amount (INR)': '最大金额 (卢比)',
  'IFSC Routing Code': '银行路由代码',
  'IFSC Code': '银行路由代码',
  'API 密钥': '接口密钥',
  'Submit bank details to withdraw available wallet funds. Transactions are processed instantly through IMPS/NEFT via upstream channels.': '提交银行卡信息以提取可用钱包余额，系统将通过上游银行即时转账通道处理结算。',

  // Extra filter / pagination / button strings
  'Apply Filters': '应用筛选',
  'Reset Filters': '重置筛选',
  'Demo Merchant': '演示商户',
  'WINPEY_M001': '万付通_M001',
  'WATCHPAY_M001': '万付通_M001',
  'merchant@winpey.com': 'merchant@watchpay.com',

  // Placeholders
  'e.g. 3044...': '例如 3044...',
  'e.g. 5000.00': '例如 5000.00',
  'e.g. 5010048392120': '例如 5010048392120',
  'e.g. 5774...': '例如 5774...',
  'e.g. HDFC0000001': '例如 HDFC0000001',
  'e.g. John Doe': '例如 张三',
  'e.g. Order#104...': '例如 Order#104...',
  'e.g. Pay#401...': '例如 Pay#401...',
  'e.g. WINPEY_D...': '例如 ORD_...',
  'e.g. WINPEY_W...': '例如 WD_...',
  'e.g. WATCHPAY_D...': '例如 ORD_...',
  'e.g. WATCHPAY_W...': '例如 WD_...',

  // Status Badges
  'PENDING': '处理中',
  'PROCESSING': '代付中',
  'SUCCESS': '成功',
  'FAILED': '失败',
  'PARTIAL': '部分支付',
  'APPROVED': '已通过',
  'REJECTED': '已拒绝',

  // Brand replacements
  'WINPEY': '万付通',
  'Winpey': '万付通',
  'WATCHPAY': '万付通',
  'WatchPay': '万付通',
  'RSPay': 'WatchPay',
  'PAYNEX': '万付通',
  'PayNex': '万付通',

  // Days
  'Mon': '周一',
  'Tue': '周二',
  'Wed': '周三',
  'Thu': '周四',
  'Fri': '周五',
  'Sat': '周六',
  'Sun': '周日',
};

// Also ensure 'RSPay' displays as 'WatchPay' even in English mode!
const EN_CLEAN_MAP = {
  'Open RSPay Payment Page →': 'Open WatchPay Payment Page →',
  'e.g. WINPEY_D...': 'e.g. ORD_...',
  'e.g. WINPEY_W...': 'e.g. WD_...',
};

export function applyDomTranslation(root, lang) {
  if (!root) return;

  // 1. Walk text nodes
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
  let node;
  while ((node = walker.nextNode())) {
    const parent = node.parentElement;
    if (!parent) continue;
    const tag = parent.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'CODE' || tag === 'PRE') continue;

    if (node.__origText === undefined) {
      node.__origText = node.nodeValue;
    }

    const orig = node.__origText;
    const trimmed = orig.trim();
    if (!trimmed) continue;

    if (lang === 'en') {
      const enVal = EN_CLEAN_MAP[trimmed] || orig;
      if (node.nodeValue !== enVal) node.nodeValue = enVal;
    } else {
      let zhVal = ZH_MAP[trimmed];
      if (!zhVal) {
        // Case-insensitive exact lookup
        const lowerKey = Object.keys(ZH_MAP).find((k) => k.toLowerCase() === trimmed.toLowerCase());
        if (lowerKey) zhVal = ZH_MAP[lowerKey];
      }
      if (!zhVal) {
        // Dynamic pattern translations (e.g. WINPEY_M001, WATCHPAY_M001, Showing X to Y of Z entries, Payment received)
        if (/^(WINPEY|WATCHPAY)_M(\d+)$/i.test(trimmed)) {
          zhVal = trimmed.replace(/^(WINPEY|WATCHPAY)_/i, '万付通_');
        } else if (/^Showing\s+(\d+)\s+to\s+(\d+)\s+of\s+(\d+)\s+entries$/i.test(trimmed)) {
          zhVal = trimmed.replace(/^Showing\s+(\d+)\s+to\s+(\d+)\s+of\s+(\d+)\s+entries$/i, '显示第 $1 至 $2 条，共 $3 条记录');
        } else if (/^Page\s+(\d+)\s+of\s+(\d+)$/i.test(trimmed)) {
          zhVal = trimmed.replace(/^Page\s+(\d+)\s+of\s+(\d+)$/i, '第 $1 / $2 页');
        } else if (/Payment received!\s*\+₹([\d.]+)\s*added to wallet/i.test(trimmed)) {
          zhVal = trimmed.replace(/Status:\s*✅\s*Payment received!\s*\+₹([\d.]+)\s*added to wallet/i, '状态：✅ 已收到付款！+₹$1 已入账');
        } else if (/\bWatchPay\b/i.test(trimmed) && /[\u4e00-\u9fa5]/.test(trimmed)) {
          zhVal = trimmed.replace(/\bWatchPay\b/gi, '万付通');
        }
      }
      if (zhVal) {
        const replaced = orig.replace(trimmed, zhVal);
        if (node.nodeValue !== replaced) node.nodeValue = replaced;
      }
    }
  }

  // 2. Walk input/textarea placeholders & titles
  const els = root.querySelectorAll('input[placeholder], textarea[placeholder], [title]');
  els.forEach((el) => {
    if (el.hasAttribute('placeholder')) {
      if (el.__origPlaceholder === undefined) {
        el.__origPlaceholder = el.getAttribute('placeholder');
      }
      const origP = el.__origPlaceholder;
      if (lang === 'en') {
        const enP = EN_CLEAN_MAP[origP] || origP;
        if (el.getAttribute('placeholder') !== enP) el.setAttribute('placeholder', enP);
      } else {
        const zhP = ZH_MAP[origP];
        if (zhP && el.getAttribute('placeholder') !== zhP) {
          el.setAttribute('placeholder', zhP);
        }
      }
    }
  });
}

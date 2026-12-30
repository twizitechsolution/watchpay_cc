import React, { useState, useEffect, createContext, useContext, useRef } from 'react';
import { 
  HashRouter as Router, 
  Routes, 
  Route, 
  Navigate, 
  Link, 
  useNavigate, 
  useLocation 
} from 'react-router-dom';
import { 
  LayoutDashboard, 
  ArrowDownLeft, 
  ArrowUpRight, 
  Key, 
  Shield,
  BookOpen, 
  Settings, 
  Users, 
  LogOut, 
  Plus, 
  User, 
  Lock, 
  CheckCircle, 
  XCircle, 
  AlertCircle, 
  RefreshCw, 
  Copy, 
  ExternalLink,
  ChevronRight,
  TrendingUp,
  Search,
  Sliders,
  DollarSign,
  Activity,
  Globe,
  Pencil,
  History,
  Flag
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer 
} from 'recharts';
import { api } from './utils/api';
import { TRANSLATIONS, applyDomTranslation } from './utils/i18n';

// =====================================================================
// GLOBAL LANGUAGE CONTEXT (Default: Chinese 'zh', toggleable with 'EN')
// =====================================================================
const LanguageContext = createContext({
  lang: 'zh',
  setLang: () => {},
  t: (k) => k,
});

function LanguageProvider({ children }) {
  const [lang, setLangState] = useState(() => localStorage.getItem('watchpay_lang') || 'zh');

  const setLang = (next) => {
    setLangState(next);
    localStorage.setItem('watchpay_lang', next);
    document.documentElement.lang = next === 'zh' ? 'zh-CN' : 'en';
  };

  useEffect(() => {
    if (window.location.hash.startsWith('#/wp-ctrl-8x4k') || window.location.pathname.startsWith('/wp-ctrl-8x4k')) {
      document.documentElement.lang = 'en';
      document.title = 'WatchPay | Admin Console';
      return;
    }
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.title = (TRANSLATIONS[lang] && TRANSLATIONS[lang].brandTitle) || 'WatchPay | Payment Gateway Platform';
  }, [lang]);

  const t = (key) => (TRANSLATIONS[lang] && TRANSLATIONS[lang][key]) || (TRANSLATIONS.en && TRANSLATIONS.en[key]) || key;

  return (
    <LanguageContext.Provider value={{ lang, setLang, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

function useLang() {
  return useContext(LanguageContext);
}

function LanguageToggle({ dark = false }) {
  const { lang, setLang } = useLang();
  return (
    <button
      type="button"
      onClick={() => setLang(lang === 'zh' ? 'en' : 'zh')}
      title={lang === 'zh' ? 'Switch to English' : '切换为中文'}
      className={`inline-flex items-center space-x-1.5 px-2.5 py-1.5 rounded-full text-xs font-bold border transition cursor-pointer flex-shrink-0 ${
        dark
          ? 'bg-slate-800 border-slate-700 text-slate-200 hover:bg-slate-700'
          : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-100 shadow-sm'
      }`}
    >
      <Globe size={13} className="text-orange-500" />
      <span>{lang === 'zh' ? 'EN' : '中文'}</span>
    </button>
  );
}

// =====================================================================
// GLOBAL TOAST NOTIFICATION UTILITY
// =====================================================================
let showToastGlobal = () => {};

export function ToastContainer() {
  const [toast, setToast] = useState(null);
  
  useEffect(() => {
    showToastGlobal = (message, type = 'success') => {
      setToast({ message, type });
      setTimeout(() => setToast(null), 4000);
    };
  }, []);

  if (!toast) return null;

  const bgClass = {
    success: 'bg-green-500 text-white shadow-green-950/20 border-green-400',
    error: 'bg-red-500 text-white shadow-red-950/20 border-red-400',
    info: 'bg-blue-500 text-white shadow-blue-950/20 border-blue-400',
  }[toast.type] || 'bg-slate-800 text-white border-slate-700';

  return (
    <div className="fixed bottom-5 right-5 z-50 animate-bounce">
      <div className={`flex items-center space-x-2.5 px-4.5 py-3 rounded-xl border shadow-xl text-sm font-medium ${bgClass}`}>
        {toast.type === 'success' && <CheckCircle size={18} />}
        {toast.type === 'error' && <XCircle size={18} />}
        {toast.type === 'info' && <AlertCircle size={18} />}
        <span>{toast.message}</span>
      </div>
    </div>
  );
}

const notify = (msg, type = 'success') => showToastGlobal(msg, type);


// =====================================================================
// 1. PREMIUM SAAS LANDING PAGE (neon details)
// =====================================================================
function LandingPage() {
  return (
    <div className="bg-slate-950 text-white min-h-screen relative overflow-hidden flex flex-col justify-between">
      {/* Decorative Neon Blurs */}
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-orange-600/10 rounded-full blur-[120px]"></div>
      <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] bg-indigo-600/10 rounded-full blur-[120px]"></div>
      
      {/* Navbar */}
      <header className="max-w-7xl mx-auto w-full px-6 py-6 flex justify-between items-center z-10">
        <div className="flex items-center space-x-2">
          <div className="w-9 h-9 bg-orange-500 rounded-lg flex items-center justify-center font-bold text-white text-xl shadow-lg shadow-orange-500/20">W</div>
          <span className="text-xl font-bold tracking-tight text-white font-mono">WIN<span className="text-orange-500">PEY</span></span>
        </div>
        <div className="flex space-x-4">
          <Link to="/merchant/login" className="px-4.5 py-2 text-sm font-medium hover:text-orange-400 transition">Merchant Portal</Link>
          <Link to="/admin/login" className="bg-orange-500 hover:bg-orange-600 text-white px-5 py-2 rounded-xl text-sm font-medium transition shadow-lg shadow-orange-500/10">Platform Admin</Link>
        </div>
      </header>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto w-full px-6 py-16 md:py-24 text-center z-10 flex-1 flex flex-col justify-center">
        <span className="text-xs font-semibold tracking-widest text-orange-500 uppercase bg-orange-950/40 border border-orange-900/40 px-3.5 py-1.5 rounded-full inline-block mx-auto mb-6">Payment Gateway Platform</span>
        <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight max-w-4xl mx-auto mb-6 leading-tight">
          Aggregated Payments Platform for <span className="bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent">Scale & Speed</span>
        </h1>
        <p className="text-slate-400 text-base md:text-lg max-w-2xl mx-auto mb-10 leading-relaxed">
          Winpey acts as a powerful payment gateway sitting between upstream processors and multiple sub-merchant clients. Deploy locally, manage wallets, verify with atomic guards, and scale.
        </p>
        
        <div className="flex flex-col sm:flex-row justify-center items-center space-y-4 sm:space-y-0 sm:space-x-5 mb-16">
          <Link to="/merchant/login" className="w-full sm:w-auto bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-bold py-4 px-8 rounded-xl transition shadow-xl shadow-orange-950/20">
            Open Merchant Portal
          </Link>
          <Link to="/admin/login" className="w-full sm:w-auto bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 font-bold py-4 px-8 rounded-xl transition">
            Super Admin Login
          </Link>
        </div>

        {/* Feature Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-left mt-8">
          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-2xl">
            <div className="w-10 h-10 bg-orange-500/10 border border-orange-500/20 rounded-xl flex items-center justify-center text-orange-500 mb-4">
              <ArrowDownLeft size={20} />
            </div>
            <h3 className="text-lg font-bold mb-2">Automated Pay-in (Deposit)</h3>
            <p className="text-slate-400 text-sm">Create digital orders, call upstream checkout cashier pages dynamically, and receive real-time webhook callback notifications.</p>
          </div>
          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-2xl">
            <div className="w-10 h-10 bg-orange-500/10 border border-orange-500/20 rounded-xl flex items-center justify-center text-orange-500 mb-4">
              <ArrowUpRight size={20} />
            </div>
            <h3 className="text-lg font-bold mb-2">Atomic Payout (Withdrawal)</h3>
            <p className="text-slate-400 text-sm">Disburse funds locally or programmatically. Protected by atomic double-spend prevention database locks.</p>
          </div>
          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-2xl">
            <div className="w-10 h-10 bg-orange-500/10 border border-orange-500/20 rounded-xl flex items-center justify-center text-orange-500 mb-4">
              <Activity size={20} />
            </div>
            <h3 className="text-lg font-bold mb-2">Sandbox Simulator</h3>
            <p className="text-slate-400 text-sm">Equipped with a built-in mock WatchPay simulation backend and interactive checkout page. Test integrations flawlessly.</p>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-900 py-6 text-center text-xs text-slate-500 z-10 bg-slate-950/80">
        © 2026 Winpey. Built with Django, React, Celery, and PostgreSQL.
      </footer>
    </div>
  );
}


// =====================================================================
// 2. MERCHANT LOGIN PORTAL
// =====================================================================
function MerchantLogin() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState('login'); // 'login', '2fa_setup', '2fa_verify'
  const [pendingToken, setPendingToken] = useState('');
  const [twoFactorSecret, setTwoFactorSecret] = useState('');
  const [provisioningUri, setProvisioningUri] = useState('');
  const [totpCode, setTotpCode] = useState('');
  const navigate = useNavigate();
  const { t, lang } = useLang();

  useEffect(() => {
    // If already logged in, redirect
    if (localStorage.getItem('paynex_access_token') && !localStorage.getItem('paynex_is_admin')) {
      navigate('/merchant/dashboard');
    }
  }, [navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await api.post('/merchant/auth/login', { username, password });
      if (data.requires_2fa) {
        setPendingToken(data.pending_token);
        setTotpCode(''); // Reset totp
        if (data.must_setup_2fa) {
          setTwoFactorSecret(data.two_factor_secret);
          setProvisioningUri(data.provisioning_uri);
          setStep('2fa_setup');
          notify('Credentials verified. Google Authenticator 2FA setup is required.');
        } else {
          setStep('2fa_verify');
          notify('Credentials verified. Enter Google Authenticator 6-digit code.');
        }
      } else {
        api.setTokens(data.access, data.refresh);
        localStorage.setItem('paynex_merchant', JSON.stringify(data.merchant));
        localStorage.removeItem('paynex_is_admin'); // safety
        notify('Logged in successfully!');
        navigate('/merchant/dashboard');
      }
    } catch (err) {
      notify(err.message || 'Login failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handle2FAVerifySubmit = async (e) => {
    e.preventDefault();
    if (!totpCode || totpCode.length !== 6 || isNaN(totpCode)) {
      notify('Please enter a valid 6-digit verification code', 'error');
      return;
    }
    setLoading(true);
    try {
      const headers = { 'Authorization': `Bearer ${pendingToken}` };
      const endpoint = step === '2fa_setup' ? '/merchant/auth/2fa/setup/verify' : '/merchant/auth/2fa/verify';
      const data = await api.post(endpoint, { code: totpCode }, { headers });
      
      api.setTokens(data.access, data.refresh);
      localStorage.setItem('paynex_merchant', JSON.stringify(data.merchant));
      localStorage.removeItem('paynex_is_admin'); // safety
      notify('Two-Factor Authentication verified successfully!');
      
      if (data.must_change_password) {
        notify('Administrator requires you to change password on first login.', 'warning');
      }
      
      navigate('/merchant/dashboard');
    } catch (err) {
      notify(err.message || '2FA Verification failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const resetFlow = () => {
    setStep('login');
    setPendingToken('');
    setTwoFactorSecret('');
    setProvisioningUri('');
    setTotpCode('');
  };

  return (
    <div className="bg-slate-950 text-white min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-orange-600/10 rounded-full blur-[120px]"></div>
      
      <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-6 sm:p-8 shadow-2xl relative">
        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-orange-500 to-amber-500"></div>
        <div className="absolute top-4 right-4 z-10">
          <LanguageToggle dark />
        </div>
        
        {step === 'login' && (
          <>
            <div className="text-center mb-7 pt-4">
              <div className="w-12 h-12 bg-orange-500 rounded-xl flex items-center justify-center font-bold text-white text-2xl mx-auto mb-3 shadow-lg shadow-orange-500/20">{t('brandBadge')}</div>
              <div className="text-lg font-extrabold tracking-tight text-white font-mono mb-2">{lang === 'zh' ? t('brand') : <>WATCH<span className="text-orange-500">PAY</span></>}</div>
              <h2 className="text-xl sm:text-2xl font-bold text-white">{t('signInTitle')}</h2>
              <p className="text-xs text-slate-400 mt-1.5">{t('signInSubtitle')}</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">{t('username')}</label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3.5 text-slate-500"><User size={16} /></span>
                  <input type="text" value={username} onChange={e => setUsername(e.target.value)} required
                         className="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 pl-10 pr-4 text-white text-sm focus:outline-none focus:ring-1 focus:ring-orange-500 focus:border-transparent transition" placeholder={t('usernamePlaceholder')} />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">{t('password')}</label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3.5 text-slate-500"><Lock size={16} /></span>
                  <input type="password" value={password} onChange={e => setPassword(e.target.value)} required
                         className="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 pl-10 pr-4 text-white text-sm focus:outline-none focus:ring-1 focus:ring-orange-500 focus:border-transparent transition" placeholder="••••••••" />
                </div>
              </div>

              <button type="submit" disabled={loading}
                      className="w-full bg-orange-500 hover:bg-orange-600 font-bold py-3.5 px-4 rounded-xl text-sm transition transform active:scale-[0.98] shadow-lg shadow-orange-500/10 flex justify-center items-center space-x-2">
                {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>{t('signIn')}</span>}
              </button>
            </form>
          </>
        )}

        {step === '2fa_setup' && (
          <div className="pt-4">
            <div className="text-center mb-6">
              <div className="w-12 h-12 bg-orange-500/10 border border-orange-500/30 rounded-xl flex items-center justify-center text-orange-500 mx-auto mb-3">
                <Shield size={22} />
              </div>
              <h3 className="text-lg font-bold text-white">{t('twoFactorSetupTitle')}</h3>
              <p className="text-[11px] text-slate-400 mt-1">{t('twoFactorSetupSubtitle')}</p>
            </div>
            
            <div className="space-y-4">
              <div className="bg-slate-950 p-4 border border-slate-800/80 rounded-xl flex flex-col items-center">
                <span className="text-[10px] text-slate-400 tracking-wide font-semibold mb-2 text-center">{t('scanQr')}</span>
                <div className="bg-white p-2 rounded-lg mb-2">
                  <img src={`https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${encodeURIComponent(provisioningUri)}`} 
                       alt="TOTP QR Code" className="w-[150px] h-[150px] block" />
                </div>
                
                <span className="text-[10px] text-slate-500 uppercase tracking-widest font-semibold mt-1 mb-1.5">{t('secretKey')}</span>
                <div className="font-mono text-xs text-orange-400 select-all bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg font-bold tracking-wider text-center w-full max-w-xs break-all">{twoFactorSecret}</div>
              </div>

              <form onSubmit={handle2FAVerifySubmit} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">{t('otpLabel')}</label>
                  <input type="text" maxLength={6} value={totpCode} onChange={e => setTotpCode(e.target.value)} required
                         className="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 px-4 text-white text-center font-mono text-lg tracking-widest focus:outline-none focus:ring-1 focus:ring-orange-500 focus:border-transparent transition" placeholder="000000" />
                </div>

                <button type="submit" disabled={loading}
                        className="w-full bg-orange-500 hover:bg-orange-600 font-bold py-3.5 px-4 rounded-xl text-sm transition transform active:scale-[0.98] shadow-lg shadow-orange-500/10 flex justify-center items-center space-x-2">
                  {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>{t('verifyAndContinue')}</span>}
                </button>
              </form>

              <button onClick={resetFlow} className="w-full text-slate-500 hover:text-white text-xs font-semibold text-center mt-2 transition">
                ← {t('backToLogin')}
              </button>
            </div>
          </div>
        )}

        {step === '2fa_verify' && (
          <div className="pt-4">
            <div className="text-center mb-6">
              <div className="w-12 h-12 bg-orange-500/10 border border-orange-500/30 rounded-xl flex items-center justify-center text-orange-500 mx-auto mb-3">
                <Shield size={22} />
              </div>
              <h3 className="text-lg font-bold text-white">{t('twoFactorVerifyTitle')}</h3>
              <p className="text-xs text-slate-400 mt-1">{t('twoFactorVerifySubtitle')}</p>
            </div>
            
            <form onSubmit={handle2FAVerifySubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">{t('otpLabel')}</label>
                <input type="text" maxLength={6} value={totpCode} onChange={e => setTotpCode(e.target.value)} required
                       className="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 px-4 text-white text-center font-mono text-xl tracking-widest focus:outline-none focus:ring-1 focus:ring-orange-500 focus:border-transparent transition" placeholder="000000" />
              </div>

              <button type="submit" disabled={loading}
                      className="w-full bg-orange-500 hover:bg-orange-600 font-bold py-3.5 px-4 rounded-xl text-sm transition transform active:scale-[0.98] shadow-lg shadow-orange-500/10 flex justify-center items-center space-x-2">
                {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>{t('verifyAndContinue')}</span>}
              </button>
            </form>

            <button onClick={resetFlow} className="w-full text-slate-500 hover:text-white text-xs font-semibold text-center mt-2 transition">
              ← {t('backToLogin')}
            </button>
          </div>
        )}

        <div className="mt-8 pt-6 border-t border-slate-800 text-center text-xs text-slate-500">
          <span>{lang === 'zh' ? '由 万付通 提供安全支付网关服务' : 'Payment Gateway provided by WatchPay.'}</span>
        </div>
      </div>
    </div>
  );
}


// =====================================================================
// 3. SUPER ADMIN LOGIN PORTAL
// =====================================================================
function AdminLogin() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState('login'); // 'login', '2fa_setup', '2fa_verify'
  const [pendingToken, setPendingToken] = useState('');
  const [twoFactorSecret, setTwoFactorSecret] = useState('');
  const [provisioningUri, setProvisioningUri] = useState('');
  const [totpCode, setTotpCode] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    document.title = 'WatchPay | Admin Console';
    document.documentElement.lang = 'en';
    if (localStorage.getItem('paynex_access_token') && localStorage.getItem('paynex_is_admin')) {
      navigate('/wp-ctrl-8x4k/dashboard');
    }
  }, [navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await api.post('/merchant/auth/login', { username, password });
      if (data.requires_2fa) {
        setPendingToken(data.pending_token);
        setTotpCode('');
        if (data.must_setup_2fa) {
          setTwoFactorSecret(data.two_factor_secret);
          setProvisioningUri(data.provisioning_uri);
          setStep('2fa_setup');
          notify('Credentials verified. Google Authenticator 2FA setup is required.');
        } else {
          setStep('2fa_verify');
          notify('Credentials verified. Enter Google Authenticator 6-digit code.');
        }
      } else {
        api.setTokens(data.access, data.refresh);
        localStorage.setItem('paynex_is_admin', 'true');
        localStorage.removeItem('paynex_merchant');
        notify('Super Admin Authenticated!');
        navigate('/wp-ctrl-8x4k/dashboard');
      }
    } catch (err) {
      notify(err.message || 'Admin authentication failed. Credentials must have superuser permissions.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handle2FAVerifySubmit = async (e) => {
    e.preventDefault();
    if (!totpCode || totpCode.length !== 6 || isNaN(totpCode)) {
      notify('Please enter a valid 6-digit verification code', 'error');
      return;
    }
    setLoading(true);
    try {
      const headers = { 'Authorization': `Bearer ${pendingToken}` };
      const endpoint = step === '2fa_setup' ? '/merchant/auth/2fa/setup/verify' : '/merchant/auth/2fa/verify';
      const data = await api.post(endpoint, { code: totpCode }, { headers });
      
      api.setTokens(data.access, data.refresh);
      localStorage.setItem('paynex_is_admin', 'true');
      localStorage.removeItem('paynex_merchant');
      notify('Super Admin Authenticated successfully!');
      
      if (data.must_change_password) {
        notify('Administrator requires you to change password on first login.', 'warning');
      }
      
      navigate('/wp-ctrl-8x4k/dashboard');
    } catch (err) {
      notify(err.message || '2FA Verification failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const resetFlow = () => {
    setStep('login');
    setPendingToken('');
    setTwoFactorSecret('');
    setProvisioningUri('');
    setTotpCode('');
  };

  return (
    <div className="bg-slate-950 text-white min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      <div className="absolute top-[-20%] right-[-10%] w-[50%] h-[50%] bg-indigo-600/10 rounded-full blur-[120px]"></div>
      
      <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl relative">
        <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 to-orange-500"></div>
        
        {step === 'login' && (
          <>
            <div className="text-center mb-8">
              <div className="w-12 h-12 bg-indigo-600 rounded-xl flex items-center justify-center font-bold text-white text-2xl mx-auto mb-4 shadow-lg shadow-indigo-600/20">A</div>
              <h2 className="text-2xl font-bold text-white">Super Admin Console</h2>
              <p className="text-xs text-slate-400 mt-1.5">Administrative secure platform credentials login</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">Admin Username</label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3.5 text-slate-500"><User size={16} /></span>
                  <input type="text" value={username} onChange={e => setUsername(e.target.value)} required
                         class="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 pl-10 pr-4 text-white text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-transparent transition" />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-400 mb-1.5">Admin Password</label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3.5 text-slate-500"><Lock size={16} /></span>
                  <input type="password" value={password} onChange={e => setPassword(e.target.value)} required
                         class="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 pl-10 pr-4 text-white text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-transparent transition" placeholder="••••••••" />
                </div>
              </div>

              <button type="submit" disabled={loading}
                      class="w-full bg-indigo-600 hover:bg-indigo-700 font-bold py-3.5 px-4 rounded-xl text-sm transition transform active:scale-[0.98] shadow-lg shadow-indigo-600/10 flex justify-center items-center space-x-2">
                {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>Access Admin Console</span>}
              </button>
            </form>
          </>
        )}

        {step === '2fa_setup' && (
          <div>
            <div className="text-center mb-6">
              <div className="w-12 h-12 bg-indigo-600/10 border border-indigo-600/30 rounded-xl flex items-center justify-center text-indigo-500 mx-auto mb-3">
                <Shield size={22} />
              </div>
              <h3 className="text-lg font-bold text-white">Secure Admin Account</h3>
              <p className="text-[11px] text-slate-400 mt-1">Google Authenticator setup is mandatory for Super Admin Panel security.</p>
            </div>
            
            <div className="space-y-4">
              <div className="bg-slate-950 p-4 border border-slate-800/80 rounded-xl flex flex-col items-center">
                <span className="text-[9px] text-slate-500 uppercase tracking-widest font-semibold mb-2">Step 1: Scan this QR Code</span>
                <div className="bg-white p-2 rounded-lg mb-2">
                  <img src={`https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${encodeURIComponent(provisioningUri)}`} 
                       alt="TOTP QR Code" className="w-[150px] h-[150px] block" />
                </div>
                
                <span className="text-[9px] text-slate-500 uppercase tracking-widest font-semibold mt-1 mb-1.5">Or enter manual setup key</span>
                <div className="font-mono text-xs text-indigo-400 select-all bg-slate-900 border border-slate-850 px-3 py-1.5 rounded-lg font-bold tracking-wider text-center w-full max-w-xs truncate">{twoFactorSecret}</div>
              </div>

              <form onSubmit={handle2FAVerifySubmit} className="space-y-4">
                <div>
                  <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Step 2: Enter 6-digit Authenticator Code</label>
                  <input type="text" maxLength={6} value={totpCode} onChange={e => setTotpCode(e.target.value)} required
                         class="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 px-4 text-white text-center font-mono text-lg tracking-widest focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-transparent transition" placeholder="000000" />
                </div>

                <button type="submit" disabled={loading}
                        class="w-full bg-indigo-600 hover:bg-indigo-700 font-bold py-3.5 px-4 rounded-xl text-sm transition transform active:scale-[0.98] shadow-lg shadow-indigo-600/10 flex justify-center items-center space-x-2">
                  {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>Verify & Continue</span>}
                </button>
              </form>

              <button onClick={resetFlow} className="w-full text-slate-500 hover:text-white text-xs font-semibold text-center mt-2 transition">
                ← Back to Login Credentials
              </button>
            </div>
          </div>
        )}

        {step === '2fa_verify' && (
          <div>
            <div className="text-center mb-6">
              <div className="w-12 h-12 bg-indigo-600/10 border border-indigo-600/30 rounded-xl flex items-center justify-center text-indigo-500 mx-auto mb-3">
                <Shield size={22} />
              </div>
              <h3 className="text-lg font-bold text-white">Enter Admin 2FA PIN</h3>
              <p className="text-xs text-slate-400 mt-1">Open the Google Authenticator app to get your 6-digit pin code</p>
            </div>
            
            <form onSubmit={handle2FAVerifySubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Authenticator 2FA Code</label>
                <input type="text" maxLength={6} value={totpCode} onChange={e => setTotpCode(e.target.value)} required
                       class="w-full bg-slate-950 border border-slate-800 rounded-xl py-3 px-4 text-white text-center font-mono text-xl tracking-widest focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-transparent transition" placeholder="000000" />
              </div>

              <button type="submit" disabled={loading}
                      class="w-full bg-indigo-600 hover:bg-indigo-700 font-bold py-3.5 px-4 rounded-xl text-sm transition transform active:scale-[0.98] shadow-lg shadow-indigo-600/10 flex justify-center items-center space-x-2">
                {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>Verify Admin Login</span>}
              </button>
            </form>

            <button onClick={resetFlow} className="w-full text-slate-500 hover:text-white text-xs font-semibold text-center mt-2 transition">
              ← Back to Login Credentials
            </button>
          </div>
        )}

        <div className="mt-8 pt-6 border-t border-slate-800 text-center text-xs text-slate-500 flex justify-between items-center">
          <span>WatchPay Admin Console</span>
          <Link to="/merchant/login" className="text-orange-400 hover:underline">Merchant Login</Link>
        </div>
      </div>
    </div>
  );
}


// =====================================================================
// 4. MERCHANT PLATFORM PANEL LAYOUT & VIEWS
// =====================================================================

function MerchantLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const { lang, t } = useLang();
  const merchantJson = localStorage.getItem('paynex_merchant');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileMenuOpen, setProfileMenuOpen] = useState(false);
  const profileMenuRef = useRef(null);
  const contentRef = useRef(null);
  
  useEffect(() => {
    if (!localStorage.getItem('paynex_access_token') || localStorage.getItem('paynex_is_admin') || !merchantJson) {
      navigate('/merchant/login');
    }
  }, [navigate, merchantJson]);

  useEffect(() => {
    // Auto close sidebar & profile dropdown when route changes
    setMobileMenuOpen(false);
    setProfileMenuOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (profileMenuRef.current && !profileMenuRef.current.contains(e.target)) {
        setProfileMenuOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Apply complete bilingual translation (text nodes + placeholders) across all merchant sub-pages
  useEffect(() => {
    const root = contentRef.current;
    if (!root) return;
    const run = () => applyDomTranslation(root, lang);
    run();
    const timer = setTimeout(run, 80);
    const timer2 = setTimeout(run, 300);
    const observer = new MutationObserver(() => run());
    observer.observe(root, { childList: true, subtree: true });
    return () => {
      clearTimeout(timer);
      clearTimeout(timer2);
      observer.disconnect();
    };
  }, [lang, location.pathname]);

  if (!merchantJson) return null;
  const merchant = JSON.parse(merchantJson);
  const displayMerchantName = lang === 'zh' && merchant.name === 'Demo Merchant' ? '演示商户' : merchant.name;
  const displayMerchantId = (merchant.merchant_id || '')
    .replace(/^(WINPEY|WATCHPAY)_/i, lang === 'zh' ? '万付通_' : 'WATCHPAY_');
  const displayMerchantEmail = (merchant.email || '').replace(/@winpey\.com$/i, '@watchpay.com');
  const displayAvatarChar = (displayMerchantName || 'W').charAt(0).toUpperCase();

  const handleLogout = () => {
    api.logout();
    notify(lang === 'zh' ? '已退出登录' : 'Logged out!');
    navigate('/merchant/login');
  };

  const navItems = [
    { label: t('navDashboard'), path: '/merchant/dashboard', icon: <LayoutDashboard size={18} /> },
    { label: t('navDeposits'), path: '/merchant/deposits', icon: <ArrowDownLeft size={18} /> },
    { label: t('navWithdrawals'), path: '/merchant/withdrawals', icon: <ArrowUpRight size={18} /> },
    { label: t('navWithdraw'), path: '/merchant/withdraw', icon: <DollarSign size={18} /> },
    { label: t('navKeys'), path: '/merchant/keys', icon: <Key size={18} /> },
    { label: t('navGuide'), path: '/merchant/guide', icon: <BookOpen size={18} /> },
    { label: t('navSecurity'), path: '/merchant/security', icon: <Shield size={18} /> },
  ];

  const renderSidebarContent = () => (
    <>
      <div>
        {/* Sidebar Logo */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-orange-500 rounded-lg flex items-center justify-center font-bold text-white text-lg">{t('brandBadge')}</div>
            <span className="text-lg font-bold tracking-tight text-white font-mono">{lang === 'zh' ? t('brand') : <>WATCH<span className="text-orange-500">PAY</span></>}</span>
          </div>
          {/* Mobile close button */}
          <button onClick={() => setMobileMenuOpen(false)} className="md:hidden text-slate-400 hover:text-white transition-colors p-1">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Profile overview */}
        <div className="p-4 bg-slate-950/40 border-b border-slate-800/50">
          <p className="text-[10px] text-slate-500 font-semibold tracking-widest uppercase">{t('clientProfile')}</p>
          <p className="text-sm font-semibold text-white truncate mt-0.5">{displayMerchantName}</p>
          <p className="text-xs text-orange-400 font-mono mt-0.5">{displayMerchantId}</p>
        </div>

        {/* Navigation Links */}
        <nav className="p-3 sm:p-4 space-y-1">
          {navItems.map((item, idx) => {
            const active = location.pathname === item.path;
            return (
              <Link key={idx} to={item.path}
                    className={`flex items-center space-x-3 px-3.5 py-2.5 sm:py-3 rounded-xl text-sm font-medium transition-all ${active ? 'bg-orange-500 text-white shadow-lg shadow-orange-500/10' : 'hover:bg-slate-800/80 hover:text-white'}`}>
                {item.icon}
                <span className="truncate">{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Sidebar Footer */}
      <div className="p-4 border-t border-slate-800">
        <button onClick={handleLogout}
                className="flex items-center space-x-3 w-full px-3.5 py-2.5 rounded-xl text-sm font-medium text-slate-400 hover:bg-slate-800 hover:text-red-400 transition">
          <LogOut size={18} />
          <span>{t('logout')}</span>
        </button>
      </div>
    </>
  );

  return (
    <div className="min-h-screen bg-slate-50 flex overflow-x-hidden">
      {/* Sidebar Desktop: Dark Navy */}
      <aside className="hidden md:flex w-60 lg:w-64 bg-slate-900 text-slate-300 flex-col justify-between flex-shrink-0 shadow-xl border-r border-slate-800">
        {renderSidebarContent()}
      </aside>

      {/* Sidebar Mobile Overlay/Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm transition-opacity" onClick={() => setMobileMenuOpen(false)}></div>
          <aside className="relative flex w-64 max-w-[80vw] bg-slate-900 text-slate-300 flex-col justify-between shadow-2xl z-50 overflow-y-auto">
            {renderSidebarContent()}
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <main className="flex-grow flex flex-col min-h-screen min-w-0 w-full overflow-x-hidden">
        {/* Top Header */}
        <header className="bg-white border-b border-slate-200 h-16 flex items-center justify-between px-3 sm:px-6 lg:px-8 flex-shrink-0 sticky top-0 z-30">
          <div className="flex items-center min-w-0">
            {/* Hamburger Trigger */}
            <button onClick={() => setMobileMenuOpen(true)}
                    className="md:hidden mr-2.5 p-2 rounded-lg bg-slate-50 border border-slate-200 text-slate-700 hover:bg-slate-100 transition flex-shrink-0">
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
            <h2 className="text-sm sm:text-base lg:text-lg font-bold text-slate-800 truncate">
              {navItems.find(item => item.path === location.pathname)?.label || t('merchantPortal')}
            </h2>
          </div>
          
          <div className="flex items-center space-x-2 sm:space-x-3 flex-shrink-0">
            {/* Translate Toggle Button right next to profile section */}
            <LanguageToggle />
            <span className="hidden lg:inline-block text-[10px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-100 px-3 py-1.5 rounded-full border border-slate-200">
              {t('merchantClient')}
            </span>
            <div ref={profileMenuRef} className="relative">
              <button
                type="button"
                onClick={() => setProfileMenuOpen((v) => !v)}
                aria-label="Open profile menu"
                className="w-8 h-8 sm:w-9 sm:h-9 bg-orange-100 hover:bg-orange-200 border border-orange-200 rounded-full flex items-center justify-center text-orange-600 font-bold text-sm flex-shrink-0 cursor-pointer transition focus:outline-none focus:ring-2 focus:ring-orange-400"
              >
                {displayAvatarChar}
              </button>

              {profileMenuOpen && (
                <div className="absolute right-0 mt-2 w-64 bg-white border border-slate-200 rounded-2xl shadow-xl z-50 overflow-hidden">
                  <div className="p-4 bg-slate-50 border-b border-slate-100">
                    <div className="flex items-center space-x-3">
                      <div className="w-10 h-10 bg-orange-500 text-white rounded-full flex items-center justify-center font-bold text-base flex-shrink-0">
                        {displayAvatarChar}
                      </div>
                      <div className="min-w-0">
                        <p className="text-sm font-bold text-slate-800 truncate">{displayMerchantName}</p>
                        <p className="text-xs text-orange-600 font-mono truncate">{displayMerchantId}</p>
                      </div>
                    </div>
                    <div className="mt-3 pt-2.5 border-t border-slate-200/70 space-y-1 text-[11px] text-slate-500">
                      {displayMerchantEmail && (
                        <div className="flex justify-between gap-2">
                          <span>{t('profileEmail')}</span>
                          <span className="text-slate-700 font-medium truncate">{displayMerchantEmail}</span>
                        </div>
                      )}
                      <div className="flex justify-between gap-2">
                        <span>{t('profileRole')}</span>
                        <span className="text-slate-700 font-semibold">{t('profileRoleValue')}</span>
                      </div>
                    </div>
                  </div>

                  <div className="p-2 space-y-1">
                    <Link
                      to="/merchant/keys"
                      onClick={() => setProfileMenuOpen(false)}
                      className="flex items-center space-x-2.5 px-3 py-2 rounded-xl text-xs font-medium text-slate-700 hover:bg-slate-100 transition"
                    >
                      <Key size={15} className="text-slate-500" />
                      <span>{t('navKeys')}</span>
                    </Link>
                    <Link
                      to="/merchant/security"
                      onClick={() => setProfileMenuOpen(false)}
                      className="flex items-center space-x-2.5 px-3 py-2 rounded-xl text-xs font-medium text-slate-700 hover:bg-slate-100 transition"
                    >
                      <Shield size={15} className="text-slate-500" />
                      <span>{t('navSecurity')}</span>
                    </Link>
                    <button
                      type="button"
                      onClick={() => {
                        setProfileMenuOpen(false);
                        handleLogout();
                      }}
                      className="w-full flex items-center space-x-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-red-600 hover:bg-red-50 transition cursor-pointer"
                    >
                      <LogOut size={15} />
                      <span>{t('logout')}</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Content Body */}
        <div ref={contentRef} className="p-3 sm:p-5 lg:p-8 flex-grow min-w-0">
          <Routes>
            <Route path="dashboard" element={<MerchantDashboard />} />
            <Route path="deposits" element={<MerchantDeposits />} />
            <Route path="withdrawals" element={<MerchantWithdrawals />} />
            <Route path="withdraw" element={<MerchantWithdrawFunds />} />
            <Route path="keys" element={<MerchantAPIKeys />} />
            <Route path="guide" element={<MerchantIntegrationGuide />} />
            <Route path="security" element={<MerchantSecuritySettings />} />
            <Route path="*" element={<Navigate to="dashboard" />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}


// =====================================================================
// MERCHANT PANEL SUB-VIEWS
// =====================================================================

function MerchantDashboard() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [recentDeposits, setRecentDeposits] = useState([]);
  const [testAmount, setTestAmount] = useState("100.00");
  const [testOrder, setTestOrder] = useState(null); // stores { payUrl, merchantOrderId, orderId, amount }
  const [testStatus, setTestStatus] = useState(null); // 'PENDING', 'SUCCESS', 'FAILED', 'EXPIRED'
  const [isGenerating, setIsGenerating] = useState(false);
  const { lang } = useLang();

  useEffect(() => {
    let intervalId = null;
    if (testOrder && testStatus === 'PENDING') {
      let count = 0;
      intervalId = setInterval(async () => {
        count += 1;
        if (count > 36) { // 3 minutes maximum (36 * 5 = 180s)
          clearInterval(intervalId);
          setTestStatus('EXPIRED');
          notify('Test payment link expired (timeout after 3 minutes)', 'warning');
          return;
        }
        try {
          const res = await api.get(`/merchant/deposit/status/?id=${testOrder.merchantOrderId}`);
          if (res.status === 'SUCCESS') {
            setTestStatus('SUCCESS');
            notify('✅ Payment received! Wallet balance updated.', 'success');
            // Fetch updated summary to refresh wallet balance display in real time without reloading the page
            const sumData = await api.get('/merchant/dashboard/summary');
            setSummary(sumData);
            
            // Also fetch recent deposits to update table
            const deps = await api.get('/merchant/deposits/?page=1');
            setRecentDeposits(deps.results ? deps.results.slice(0, 5) : []);
            
            clearInterval(intervalId);
          } else if (res.status === 'FAILED') {
            setTestStatus('FAILED');
            notify('❌ Payment failed or cancelled.', 'error');
            clearInterval(intervalId);
          }
        } catch (err) {
          console.error("Polling status error:", err);
        }
      }, 5000);
    }
    return () => {
      if (intervalId) clearInterval(intervalId);
    };
  }, [testOrder, testStatus]);

  const handleGenerateTestLink = async () => {
    setIsGenerating(true);
    setTestOrder(null);
    setTestStatus(null);
    try {
      const res = await api.post('/merchant/test-deposit/', { amount: testAmount });
      setTestOrder(res);
      setTestStatus('PENDING');
      notify('Test payment link generated successfully!', 'success');
    } catch (err) {
      notify(err.message || 'Failed to generate test payment link', 'error');
    } finally {
      setIsGenerating(false);
    }
  };

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const sumData = await api.get('/merchant/dashboard/summary');
        setSummary(sumData);
        
        // Fetch recent deposits
        const deps = await api.get('/merchant/deposits/?page=1');
        setRecentDeposits(deps.results ? deps.results.slice(0, 5) : []);
      } catch (err) {
        notify(err.message, 'error');
      } finally {
        setLoading(false);
      }
    };
    fetchSummary();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="animate-spin text-orange-500" size={32} />
      </div>
    );
  }

  // Simulated 7 day graph data based on balance
  const chartData = [
    { name: 'Mon', volume: summary.total_deposits_today ? (summary.total_deposits_today * 0.4) : 0 },
    { name: 'Tue', volume: summary.total_deposits_today ? (summary.total_deposits_today * 0.6) : 0 },
    { name: 'Wed', volume: summary.total_deposits_today ? (summary.total_deposits_today * 0.5) : 0 },
    { name: 'Thu', volume: summary.total_deposits_today ? (summary.total_deposits_today * 0.8) : 0 },
    { name: 'Fri', volume: summary.total_deposits_today ? (summary.total_deposits_today * 0.9) : 0 },
    { name: 'Sat', volume: summary.total_deposits_today ? (summary.total_deposits_today * 0.7) : 0 },
    { name: 'Sun', volume: summary.total_deposits_today || 0 },
  ];

  return (
    <div className="space-y-6 min-w-0">
      {/* Metrics Row — Fully Responsive, Zero Overflow */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
        <div className="bg-white border border-slate-200 p-4 sm:p-5 rounded-2xl shadow-sm hover:shadow-md transition min-w-0">
          <span className="block text-[11px] font-semibold text-slate-400 tracking-wider uppercase truncate">Wallet Balance</span>
          <h3 className="text-xl xl:text-2xl font-bold text-slate-800 mt-2 tabular-nums break-words">
            {summary.wallet_balance.toFixed(2)} <span className="text-xs font-semibold text-slate-500">INR</span>
          </h3>
          <p className="text-[11px] text-green-600 font-semibold mt-1">Available for Payouts</p>
        </div>
        <div className="bg-white border border-slate-200 p-4 sm:p-5 rounded-2xl shadow-sm hover:shadow-md transition min-w-0">
          <span className="block text-[11px] font-semibold text-slate-400 tracking-wider uppercase truncate">Pending Balance</span>
          <h3 className="text-xl xl:text-2xl font-bold text-slate-800 mt-2 tabular-nums break-words">
            {summary.pending_balance.toFixed(2)} <span className="text-xs font-semibold text-slate-500">INR</span>
          </h3>
          <p className="text-[11px] text-amber-500 font-semibold mt-1">Held in transaction queue</p>
        </div>
        <div className="bg-white border border-slate-200 p-4 sm:p-5 rounded-2xl shadow-sm hover:shadow-md transition min-w-0">
          <span className="block text-[11px] font-semibold text-slate-400 tracking-wider uppercase truncate">Today's Deposits</span>
          <h3 className="text-xl xl:text-2xl font-bold text-slate-800 mt-2 tabular-nums break-words">
            {summary.total_deposits_today.toFixed(2)} <span className="text-xs font-semibold text-slate-500">INR</span>
          </h3>
          <p className="text-[11px] text-slate-400 mt-1">Successful collect orders</p>
        </div>
        <div className="bg-white border border-slate-200 p-4 sm:p-5 rounded-2xl shadow-sm hover:shadow-md transition min-w-0">
          <span className="block text-[11px] font-semibold text-slate-400 tracking-wider uppercase truncate">Today's Payouts</span>
          <h3 className="text-xl xl:text-2xl font-bold text-slate-800 mt-2 tabular-nums break-words">
            {summary.total_withdrawals_today.toFixed(2)} <span className="text-xs font-semibold text-slate-500">INR</span>
          </h3>
          <p className="text-[11px] text-slate-400 mt-1">Settled payout requests</p>
        </div>
        <div className="bg-white border border-slate-200 p-4 sm:p-5 rounded-2xl shadow-sm hover:shadow-md transition min-w-0 sm:col-span-2 lg:col-span-1">
          <span className="block text-[11px] font-semibold text-slate-400 tracking-wider uppercase truncate">Collect Success Rate</span>
          <h3 className="text-xl xl:text-2xl font-bold text-slate-800 mt-2 tabular-nums">{summary.success_rate}%</h3>
          <p className="text-[11px] text-green-600 font-semibold mt-1 flex items-center"><TrendingUp size={11} className="mr-1 flex-shrink-0" /> High volume processed</p>
        </div>
      </div>

      {/* Chart & Live sandbox guide */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Deposit Chart */}
        <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm lg:col-span-2">
          <div className="flex justify-between items-center mb-6">
            <h3 className="font-bold text-slate-800">Deposit Volume Graph</h3>
            <span className="text-xs text-slate-400 font-medium">Last 7 Days (Volume)</span>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorVolume" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#F97316" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#F97316" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F1F5F9" />
                <XAxis dataKey="name" stroke="#94A3B8" fontSize={11} tickLine={false} />
                <YAxis stroke="#94A3B8" fontSize={11} tickLine={false} />
                <Tooltip />
                <Area type="monotone" dataKey="volume" stroke="#F97316" strokeWidth={2.5} fillOpacity={1} fill="url(#colorVolume)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Orders Overview Card (replaces removed Test WatchPay Integration box) */}
        <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-5">
              <h3 className="font-bold text-slate-800">{lang === 'zh' ? '订单统计概览' : 'Orders Overview'}</h3>
              <span className="text-[11px] font-semibold text-orange-600 bg-orange-50 border border-orange-200 px-2.5 py-0.5 rounded-full">
                {lang === 'zh' ? '实时' : 'Live'}
              </span>
            </div>

            {(() => {
              const totalCount = recentDeposits.length;
              const successCount = recentDeposits.filter(d => d.status === 'SUCCESS').length;
              const pendingCount = recentDeposits.filter(d => d.status === 'PENDING').length;
              const failedCount = recentDeposits.filter(d => d.status === 'FAILED').length;
              const pct = (n) => totalCount > 0 ? Math.round((n / totalCount) * 100) : 0;
              const rows = [
                { label: lang === 'zh' ? '成功订单' : 'Successful Orders', count: successCount, bar: 'bg-emerald-500', text: 'text-emerald-600' },
                { label: lang === 'zh' ? '处理中订单' : 'Pending Orders', count: pendingCount, bar: 'bg-amber-500', text: 'text-amber-600' },
                { label: lang === 'zh' ? '失败/过期订单' : 'Failed / Expired', count: failedCount, bar: 'bg-red-500', text: 'text-red-600' },
              ];
              return (
                <div className="space-y-4">
                  <div className="flex items-end justify-between bg-slate-50 border border-slate-200 rounded-xl p-4">
                    <div>
                      <p className="text-[11px] text-slate-500 font-semibold uppercase tracking-wider">{lang === 'zh' ? '近期总订单数' : 'Recent Total Orders'}</p>
                      <p className="text-3xl font-extrabold text-slate-800 mt-1 tabular-nums">{totalCount}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-[11px] text-slate-400 font-medium">{lang === 'zh' ? '成功率' : 'Success Rate'}</p>
                      <p className="text-lg font-bold text-emerald-600 tabular-nums">{summary.success_rate}%</p>
                    </div>
                  </div>

                  <div className="space-y-3">
                    {rows.map((r, i) => (
                      <div key={i}>
                        <div className="flex justify-between text-xs mb-1">
                          <span className="font-medium text-slate-600">{r.label}</span>
                          <span className={`font-bold tabular-nums ${r.text}`}>{r.count} ({pct(r.count)}%)</span>
                        </div>
                        <div className="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
                          <div className={`h-full rounded-full transition-all ${r.bar}`} style={{ width: `${pct(r.count)}%` }} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })()}
          </div>

          <div className="grid grid-cols-2 gap-2.5 mt-5 pt-4 border-t border-slate-100">
            <Link to="/merchant/deposits" className="text-center bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-xs py-2.5 rounded-xl transition">
              {lang === 'zh' ? '代收记录' : 'Deposit Orders'}
            </Link>
            <Link to="/merchant/withdraw" className="text-center bg-orange-500 hover:bg-orange-600 text-white font-semibold text-xs py-2.5 rounded-xl transition">
              {lang === 'zh' ? '申请提现' : 'Request Payout'}
            </Link>
          </div>
        </div>
      </div>

      {/* Recent Deposits Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="p-6 border-b border-slate-100 flex justify-between items-center">
          <h3 className="font-bold text-slate-800">Recent Deposit Transactions</h3>
          <Link to="/merchant/deposits" className="text-xs font-semibold text-orange-500 hover:underline">View All</Link>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-500">
            <thead className="text-xs text-slate-400 uppercase bg-slate-50">
              <tr>
                <th className="px-6 py-4 font-semibold">Order ID</th>
                <th className="px-6 py-4 font-semibold">Username</th>
                <th className="px-6 py-4 font-semibold">Amount</th>
                <th className="px-6 py-4 font-semibold">Status</th>
                <th className="px-6 py-4 font-semibold">UTR</th>
                <th className="px-6 py-4 font-semibold">Created At</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {recentDeposits.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-8 text-slate-400">No deposits recorded yet.</td>
                </tr>
              ) : (
                recentDeposits.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className="px-6 py-4 font-semibold text-slate-700 font-mono">{item.platform_order_id}</td>
                    <td className="px-6 py-4 font-medium text-slate-800">{item.user_name}</td>
                    <td className="px-6 py-4 font-semibold text-slate-800">{item.amount} {item.currency}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-2.5 py-1 text-xs font-semibold rounded-full border ${
                        item.status === 'SUCCESS' ? 'text-green-700 bg-green-50 border-green-200' :
                        item.status === 'PENDING' ? 'text-amber-700 bg-amber-50 border-amber-200' :
                        'text-red-700 bg-red-50 border-red-200'
                      }`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 font-mono text-slate-600">{item.utr || '-'}</td>
                    <td className="px-6 py-4 text-xs">{new Date(item.created_at).toLocaleString()}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

function MerchantDeposits() {
  const [deposits, setDeposits] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedOrder, setSelectedOrder] = useState(null); // Drawer metadata

  // Advanced Filters State
  const [filterStatus, setFilterStatus] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [amountMin, setAmountMin] = useState('');
  const [amountMax, setAmountMax] = useState('');
  const [utrQuery, setUtrQuery] = useState('');
  const [mchOrderQuery, setMchOrderQuery] = useState('');
  const [platOrderQuery, setPlatOrderQuery] = useState('');
  
  // Pagination State
  const [currentPage, setCurrentPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  // Filters Collapsed State
  const [filtersOpen, setFiltersOpen] = useState(false);

  const fetchDeposits = async () => {
    setLoading(true);
    try {
      const path = `/merchant/deposits/?page=${currentPage}&status=${filterStatus}&date_from=${dateFrom}&date_to=${dateTo}&amount_min=${amountMin}&amount_max=${amountMax}&utr=${utrQuery}&platform_order_id=${platOrderQuery}&merchant_order_id=${mchOrderQuery}`;
      const data = await api.get(path);
      
      setDeposits(data.results || data);
      setTotalCount(data.count || (data.results ? data.results.length : data.length));
      setTotalPages(Math.ceil((data.count || 1) / 20));
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDeposits();
  }, [currentPage, filterStatus]);

  const handleApplyFilters = (e) => {
    if (e) e.preventDefault();
    setCurrentPage(1);
    fetchDeposits();
  };

  const handleResetFilters = () => {
    setDateFrom('');
    setDateTo('');
    setAmountMin('');
    setAmountMax('');
    setUtrQuery('');
    setMchOrderQuery('');
    setPlatOrderQuery('');
    setFilterStatus('');
    setCurrentPage(1);
    // Since state updates are async, trigger fetch right after in next tick
    setTimeout(() => {
      fetchDeposits();
    }, 0);
  };

  const renderPaginationNumbers = () => {
    const pages = [];
    for (let i = 1; i <= totalPages; i++) {
      pages.push(
        <button
          key={i}
          onClick={() => setCurrentPage(i)}
          className={`w-8 h-8 rounded-lg text-xs font-semibold border transition ${
            currentPage === i 
              ? 'bg-orange-500 text-white border-orange-500 shadow-md shadow-orange-500/10' 
              : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-650'
          }`}
        >
          {i}
        </button>
      );
    }
    return pages;
  };

  return (
    <div className="space-y-6 relative min-h-[500px]">
      {/* Quick Status Filters Bar */}
      <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
        <div className="flex space-x-2 overflow-x-auto w-full md:w-auto pb-2 md:pb-0">
          {['', 'SUCCESS', 'PENDING', 'FAILED', 'PARTIAL'].map((statusOption) => (
            <button key={statusOption}
                    onClick={() => { setFilterStatus(statusOption); setCurrentPage(1); }}
                    className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition whitespace-nowrap ${
                      filterStatus === statusOption ? 'bg-orange-500 text-white border-orange-500' : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-650'
                    }`}>
              {statusOption || 'ALL STATUS'}
            </button>
          ))}
        </div>

        <button 
          onClick={() => setFiltersOpen(!filtersOpen)}
          className="w-full md:w-auto px-4 py-2 flex items-center justify-center space-x-2 text-xs font-bold text-slate-600 bg-white hover:bg-slate-50 border border-slate-200 rounded-lg transition"
        >
          <Sliders size={14} className="text-orange-500" />
          <span>{filtersOpen ? 'Hide Search Filters' : 'Advanced Search Filters'}</span>
        </button>
      </div>

      {/* Advanced Razorpay-Style Filters Card */}
      {filtersOpen && (
        <form onSubmit={handleApplyFilters} className="bg-white border border-slate-200 p-5 rounded-2xl shadow-sm space-y-4">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Search Parameters</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Platform Order ID</label>
              <input type="text" placeholder="e.g. WINPEY_D..." value={platOrderQuery} onChange={e => setPlatOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Merchant Order ID</label>
              <input type="text" placeholder="e.g. Order#104..." value={mchOrderQuery} onChange={e => setMchOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Transaction UTR</label>
              <input type="text" placeholder="e.g. 3044..." value={utrQuery} onChange={e => setUtrQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Status</label>
              <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition">
                <option value="">ALL STATUS</option>
                <option value="SUCCESS">SUCCESS</option>
                <option value="PENDING">PENDING</option>
                <option value="FAILED">FAILED</option>
                <option value="PARTIAL">PARTIAL</option>
              </select>
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Min Amount (INR)</label>
              <input type="number" placeholder="Min" value={amountMin} onChange={e => setAmountMin(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Max Amount (INR)</label>
              <input type="number" placeholder="Max" value={amountMax} onChange={e => setAmountMax(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Start Date</label>
              <input type="date" value={dateFrom} onChange={e => setDateFrom(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">End Date</label>
              <input type="date" value={dateTo} onChange={e => setDateTo(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
          </div>
          <div className="flex justify-end space-x-2.5 pt-2">
            <button type="button" onClick={handleResetFilters}
                    className="px-4 py-2 text-xs font-bold text-slate-500 bg-slate-100 hover:bg-slate-200 border border-slate-200 rounded-xl transition">
              Reset Filters
            </button>
            <button type="submit"
                    className="px-4 py-2 text-xs font-bold text-white bg-orange-500 hover:bg-orange-600 rounded-xl shadow-md shadow-orange-500/10 transition">
              Apply Filters
            </button>
          </div>
        </form>
      )}

      {/* Main Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-500">
            <thead className="text-xs text-slate-400 uppercase bg-slate-50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold">Platform Order ID</th>
                <th className="px-6 py-4 font-semibold">Merchant Order ID</th>
                <th className="px-6 py-4 font-semibold">User</th>
                <th className="px-6 py-4 font-semibold">Amount</th>
                <th className="px-6 py-4 font-semibold">Received</th>
                <th className="px-6 py-4 font-semibold">Fee</th>
                <th className="px-6 py-4 font-semibold">Net Credit</th>
                <th className="px-6 py-4 font-semibold">Status</th>
                <th className="px-6 py-4 font-semibold">UTR</th>
                <th className="px-6 py-4 font-semibold">Date & Time</th>
                <th className="px-6 py-4 font-semibold">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={11} className="text-center py-8">
                    <RefreshCw className="animate-spin text-orange-500 inline mr-2" size={18} /> Loading...
                  </td>
                </tr>
              ) : deposits.length === 0 ? (
                <tr>
                  <td colSpan={11} className="text-center py-8 text-slate-400">No deposit orders found.</td>
                </tr>
              ) : (
                deposits.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className="px-6 py-4 font-semibold text-slate-700 font-mono">{item.platform_order_id}</td>
                    <td className="px-6 py-4 font-mono text-slate-500">{item.merchant_order_id}</td>
                    <td className="px-6 py-4 font-medium text-slate-800">{item.user_name}</td>
                    <td className="px-6 py-4 font-semibold text-slate-800">{parseFloat(item.amount).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-semibold text-slate-800">{parseFloat(item.actual_amount).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-medium text-red-500">{parseFloat(item.fee_charged || 0).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-bold text-green-600">{parseFloat(item.net_amount || 0).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-2.5 py-1 text-xs font-semibold rounded-full border ${
                        item.status === 'SUCCESS' ? 'text-green-700 bg-green-50 border-green-200' :
                        item.status === 'PENDING' ? 'text-amber-700 bg-amber-50 border-amber-200' :
                        item.status === 'PARTIAL' ? 'text-blue-700 bg-blue-50 border-blue-200' :
                        'text-red-700 bg-red-50 border-red-200'
                      }`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 font-mono text-xs">{item.utr || '-'}</td>
                    <td className="px-6 py-4 text-xs text-slate-500 whitespace-nowrap">
                      {new Date(item.created_at).toLocaleString('en-IN', {
                        day: '2-digit', month: '2-digit', year: 'numeric',
                        hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true
                      })}
                    </td>
                    <td className="px-6 py-4">
                      <button onClick={() => setSelectedOrder(item)}
                              className="text-xs font-bold text-orange-500 hover:text-orange-600 flex items-center">
                        Details <ChevronRight size={14} />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Pagination Nav Bar */}
      {!loading && totalPages > 1 && (
        <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col sm:flex-row justify-between items-center space-y-3 sm:space-y-0 text-slate-500">
          <span className="text-xs font-semibold">
            Showing {((currentPage - 1) * 20) + 1} to {Math.min(currentPage * 20, totalCount)} of {totalCount} entries
          </span>
          <div className="flex space-x-1.5 items-center">
            <button
              disabled={currentPage === 1}
              onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-600 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Previous
            </button>
            
            {renderPaginationNumbers()}
            
            <button
              disabled={currentPage === totalPages}
              onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-600 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {/* Sliding Detailed Metadata Side Drawer */}
      {selectedOrder && (
        <div className="fixed inset-0 z-50 overflow-hidden">
          <div className="absolute inset-0 bg-slate-950/40 backdrop-blur-sm" onClick={() => setSelectedOrder(null)}></div>
          
          <div className="absolute inset-y-0 right-0 max-w-full flex">
            <div className="w-screen max-w-xl bg-white shadow-2xl flex flex-col justify-between">
              <div className="flex-1 overflow-y-auto p-8">
                <div className="flex justify-between items-center mb-6">
                  <h3 className="text-lg font-bold text-slate-800">Order Metadata</h3>
                  <button onClick={() => setSelectedOrder(null)} className="text-slate-400 hover:text-slate-600 text-lg">×</button>
                </div>

                <div className="space-y-6">
                  {/* General order summary card */}
                  <div className="border border-slate-200 rounded-xl p-5 bg-slate-50/50 space-y-4">
                    <div className="flex justify-between">
                      <span className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Platform Order ID</span>
                      <span className="font-mono text-sm font-semibold text-slate-800">{selectedOrder.platform_order_id}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Merchant Order ID</span>
                      <span className="font-mono text-sm text-slate-800">{selectedOrder.merchant_order_id}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Billing Amount</span>
                      <span className="font-bold text-slate-800">{parseFloat(selectedOrder.amount).toFixed(2)} {selectedOrder.currency}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-xs text-slate-400 uppercase tracking-wider font-semibold">Received Amount</span>
                      <span className="font-bold text-green-600">{parseFloat(selectedOrder.actual_amount).toFixed(2)} {selectedOrder.currency}</span>
                    </div>
                  </div>

                  {/* Customer Information */}
                  <div className="space-y-3.5">
                    <h4 className="font-semibold text-sm text-slate-700">Billing details</h4>
                    <div className="grid grid-cols-2 gap-4 text-xs border border-slate-100 rounded-xl p-4">
                      <div>
                        <p className="text-slate-400">Customer name</p>
                        <p className="font-medium text-slate-800 mt-0.5">{selectedOrder.user_name}</p>
                      </div>
                      <div>
                        <p className="text-slate-400">Currency</p>
                        <p className="font-medium text-slate-800 mt-0.5">{selectedOrder.currency}</p>
                      </div>
                      <div>
                        <p className="text-slate-400">UTR Serial Number</p>
                        <p className="font-mono font-medium text-amber-500 mt-0.5">{selectedOrder.utr || '-'}</p>
                      </div>
                      <div>
                        <p className="text-slate-400">Platform Status</p>
                        <p className="font-medium text-slate-800 mt-0.5">{selectedOrder.status}</p>
                      </div>
                    </div>
                  </div>

                  {/* Cashier Page Sandbox Link */}
                  {selectedOrder.status === 'PENDING' && (
                    <div className="border border-orange-200 bg-orange-50/50 rounded-xl p-4 text-xs leading-relaxed text-orange-800">
                      <p className="font-semibold mb-1">UPI Simulated Cashier Page Available</p>
                      <p className="mb-3">This collect order is pending. You can click the sandbox link to simulate customer UTR entering and callback.</p>
                      <a href={selectedOrder.pay_url} target="_blank" rel="noreferrer"
                         className="inline-flex items-center space-x-1.5 font-bold text-orange-600 hover:text-orange-700 bg-white border border-orange-200 px-3 py-1.5 rounded-lg shadow-sm">
                        <span>Open Simulator Cashier</span>
                        <ExternalLink size={12} />
                      </a>
                    </div>
                  )}

                  {/* Raw Webhook JSON response */}
                  <div className="space-y-3">
                    <h4 className="font-semibold text-sm text-slate-700">Raw Callback Inbound Log</h4>
                    <pre className="bg-slate-900 text-green-400 rounded-xl p-4.5 font-mono text-[10px] leading-relaxed overflow-x-auto">
                      {selectedOrder.rspay_callback_raw ? 
                        JSON.stringify(selectedOrder.rspay_callback_raw, null, 2) : 
                        "// Callback webhook has not fired yet (Pending)"}
                    </pre>
                  </div>
                </div>
              </div>

              <div className="border-t border-slate-200 p-6 bg-slate-50 flex justify-end">
                <button onClick={() => setSelectedOrder(null)}
                        className="bg-slate-800 hover:bg-slate-700 text-white font-medium text-xs px-5 py-2.5 rounded-lg">
                  Close panel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function MerchantWithdrawals() {
  const [withdrawals, setWithdrawals] = useState([]);
  const [loading, setLoading] = useState(true);

  // Advanced Filters State
  const [filterStatus, setFilterStatus] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [amountMin, setAmountMin] = useState('');
  const [amountMax, setAmountMax] = useState('');
  const [utrQuery, setUtrQuery] = useState('');
  const [mchOrderQuery, setMchOrderQuery] = useState('');
  const [platOrderQuery, setPlatOrderQuery] = useState('');
  
  // Pagination State
  const [currentPage, setCurrentPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  // Filters Collapsed State
  const [filtersOpen, setFiltersOpen] = useState(false);

  const fetchWithdrawals = async () => {
    setLoading(true);
    try {
      const path = `/merchant/withdrawals/?page=${currentPage}&status=${filterStatus}&date_from=${dateFrom}&date_to=${dateTo}&amount_min=${amountMin}&amount_max=${amountMax}&utr=${utrQuery}&platform_order_id=${platOrderQuery}&merchant_order_id=${mchOrderQuery}`;
      const data = await api.get(path);
      
      setWithdrawals(data.results || data);
      setTotalCount(data.count || (data.results ? data.results.length : data.length));
      setTotalPages(Math.ceil((data.count || 1) / 20));
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWithdrawals();
  }, [currentPage, filterStatus]);

  const handleApplyFilters = (e) => {
    if (e) e.preventDefault();
    setCurrentPage(1);
    fetchWithdrawals();
  };

  const handleResetFilters = () => {
    setDateFrom('');
    setDateTo('');
    setAmountMin('');
    setAmountMax('');
    setUtrQuery('');
    setMchOrderQuery('');
    setPlatOrderQuery('');
    setFilterStatus('');
    setCurrentPage(1);
    // Since state updates are async, trigger fetch right after in next tick
    setTimeout(() => {
      fetchWithdrawals();
    }, 0);
  };

  const renderPaginationNumbers = () => {
    const pages = [];
    for (let i = 1; i <= totalPages; i++) {
      pages.push(
        <button
          key={i}
          onClick={() => setCurrentPage(i)}
          className={`w-8 h-8 rounded-lg text-xs font-semibold border transition ${
            currentPage === i 
              ? 'bg-orange-500 text-white border-orange-500 shadow-md shadow-orange-500/10' 
              : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-650'
          }`}
        >
          {i}
        </button>
      );
    }
    return pages;
  };

  return (
    <div className="space-y-6">
      {/* Quick Status Filters Bar */}
      <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
        <div className="flex space-x-2 overflow-x-auto w-full md:w-auto pb-2 md:pb-0">
          {['', 'SUCCESS', 'PROCESSING', 'FAILED', 'PENDING'].map((statusOption) => (
            <button key={statusOption}
                    onClick={() => { setFilterStatus(statusOption); setCurrentPage(1); }}
                    className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition whitespace-nowrap ${
                      filterStatus === statusOption ? 'bg-orange-500 text-white border-orange-500' : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-650'
                    }`}>
              {statusOption || 'ALL STATUS'}
            </button>
          ))}
        </div>

        <button 
          onClick={() => setFiltersOpen(!filtersOpen)}
          className="w-full md:w-auto px-4 py-2 flex items-center justify-center space-x-2 text-xs font-bold text-slate-600 bg-white hover:bg-slate-50 border border-slate-200 rounded-lg transition"
        >
          <Sliders size={14} className="text-orange-500" />
          <span>{filtersOpen ? 'Hide Search Filters' : 'Advanced Search Filters'}</span>
        </button>
      </div>

      {/* Advanced Razorpay-Style Filters Card */}
      {filtersOpen && (
        <form onSubmit={handleApplyFilters} className="bg-white border border-slate-200 p-5 rounded-2xl shadow-sm space-y-4">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Search Parameters</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Platform Payout ID</label>
              <input type="text" placeholder="e.g. WINPEY_W..." value={platOrderQuery} onChange={e => setPlatOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Merchant Payout ID</label>
              <input type="text" placeholder="e.g. Pay#401..." value={mchOrderQuery} onChange={e => setMchOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Transaction UTR</label>
              <input type="text" placeholder="e.g. 5774..." value={utrQuery} onChange={e => setUtrQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Status</label>
              <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition">
                <option value="">ALL STATUS</option>
                <option value="SUCCESS">SUCCESS</option>
                <option value="PROCESSING">PROCESSING</option>
                <option value="FAILED">FAILED</option>
                <option value="PENDING">PENDING</option>
              </select>
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Min Amount (INR)</label>
              <input type="number" placeholder="Min" value={amountMin} onChange={e => setAmountMin(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Max Amount (INR)</label>
              <input type="number" placeholder="Max" value={amountMax} onChange={e => setAmountMax(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Start Date</label>
              <input type="date" value={dateFrom} onChange={e => setDateFrom(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">End Date</label>
              <input type="date" value={dateTo} onChange={e => setDateTo(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-orange-500 transition" />
            </div>
          </div>
          <div className="flex justify-end space-x-2.5 pt-2">
            <button type="button" onClick={handleResetFilters}
                    className="px-4 py-2 text-xs font-bold text-slate-500 bg-slate-100 hover:bg-slate-200 border border-slate-200 rounded-xl transition">
              Reset Filters
            </button>
            <button type="submit"
                    className="px-4 py-2 text-xs font-bold text-white bg-orange-500 hover:bg-orange-600 rounded-xl shadow-md shadow-orange-500/10 transition">
              Apply Filters
            </button>
          </div>
        </form>
      )}

      {/* Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-500">
            <thead className="text-xs text-slate-400 uppercase bg-slate-50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold">Platform Order ID</th>
                <th className="px-6 py-4 font-semibold">Merchant Order ID</th>
                <th className="px-6 py-4 font-semibold">Payee Name</th>
                <th className="px-6 py-4 font-semibold">Account number</th>
                <th className="px-6 py-4 font-semibold">IFSC Code</th>
                <th className="px-6 py-4 font-semibold">Payout Disbursed</th>
                <th className="px-6 py-4 font-semibold">Surcharge Fee</th>
                <th className="px-6 py-4 font-semibold">Total Wallet Debit</th>
                <th className="px-6 py-4 font-semibold">Status</th>
                <th className="px-6 py-4 font-semibold">UTR</th>
                <th className="px-6 py-4 font-semibold">Date & Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={11} className="text-center py-8">
                    <RefreshCw className="animate-spin text-orange-500 inline mr-2" size={18} /> Loading...
                  </td>
                </tr>
              ) : withdrawals.length === 0 ? (
                <tr>
                  <td colSpan={11} className="text-center py-8 text-slate-400">No withdrawal records found.</td>
                </tr>
              ) : (
                withdrawals.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className="px-6 py-4 font-semibold text-slate-700 font-mono">{item.platform_order_id}</td>
                    <td className="px-6 py-4 font-mono text-slate-500">{item.merchant_order_id}</td>
                    <td className="px-6 py-4 font-medium text-slate-800">{item.account_name}</td>
                    <td className="px-6 py-4 font-mono text-slate-700">{item.account_number}</td>
                    <td className="px-6 py-4 font-mono text-slate-600">{item.ifsc_code}</td>
                    <td className="px-6 py-4 font-semibold text-slate-800">{parseFloat(item.amount).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-medium text-red-500">{parseFloat(item.fee_charged || 0).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-bold text-slate-900">{parseFloat(parseFloat(item.amount) + parseFloat(item.fee_charged || 0)).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-2.5 py-1 text-xs font-semibold rounded-full border ${
                        item.status === 'SUCCESS' ? 'text-green-700 bg-green-50 border-green-200' :
                        item.status === 'PROCESSING' || item.status === 'PENDING' ? 'text-amber-700 bg-amber-50 border-amber-200' :
                        'text-red-700 bg-red-50 border-red-200'
                      }`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 font-mono text-xs">{item.utr || '-'}</td>
                    <td className="px-6 py-4 text-xs text-slate-500 whitespace-nowrap">
                      {new Date(item.created_at).toLocaleString('en-IN', {
                        day: '2-digit', month: '2-digit', year: 'numeric',
                        hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true
                      })}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Pagination Nav Bar */}
      {!loading && totalPages > 1 && (
        <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col sm:flex-row justify-between items-center space-y-3 sm:space-y-0 text-slate-500">
          <span className="text-xs font-semibold">
            Showing {((currentPage - 1) * 20) + 1} to {Math.min(currentPage * 20, totalCount)} of {totalCount} entries
          </span>
          <div className="flex space-x-1.5 items-center">
            <button
              disabled={currentPage === 1}
              onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-650 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Previous
            </button>
            
            {renderPaginationNumbers()}
            
            <button
              disabled={currentPage === totalPages}
              onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-650 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function MerchantWithdrawFunds() {
  const [amount, setAmount] = useState('');
  const [accountName, setAccountName] = useState('');
  const [accountNumber, setAccountNumber] = useState('');
  const [ifscCode, setIfscCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [availableBal, setAvailableBal] = useState(0.00);

  useEffect(() => {
    const fetchBalance = async () => {
      try {
        const sum = await api.get('/merchant/dashboard/summary');
        setAvailableBal(sum.wallet_balance);
      } catch (err) {
        console.error(err);
      }
    };
    fetchBalance();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (parseFloat(amount) > availableBal) {
      notify('Requested withdrawal amount exceeds available wallet balance', 'error');
      return;
    }
    
    setLoading(true);
    try {
      const payload = {
        amount,
        account_name: accountName,
        account_number: accountNumber,
        ifsc_code: ifscCode
      };
      await api.post('/merchant/withdraw/request', payload);
      notify('Withdrawal payout requested successfully! Upstream processing has started.');
      // Reset
      setAmount('');
      setAccountName('');
      setAccountNumber('');
      setIfscCode('');
      // Refetch balance
      const sum = await api.get('/merchant/dashboard/summary');
      setAvailableBal(sum.wallet_balance);
    } catch (err) {
      notify(err.message || 'Withdrawal request failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm">
        <h3 className="font-bold text-slate-800 text-lg mb-2">Request Bank Settlement</h3>
        <p className="text-xs text-slate-400 leading-relaxed mb-6">
          Submit bank details to withdraw available wallet funds. Transactions are processed instantly through IMPS/NEFT via upstream channels.
        </p>

        {/* Current Balance card */}
        <div className="bg-slate-900 text-white rounded-xl p-5 border border-slate-800 flex justify-between items-center mb-6">
          <div>
            <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">Available Wallet Balance</p>
            <p className="text-3xl font-extrabold mt-1 text-white">{availableBal.toFixed(2)} <span className="text-sm font-semibold text-orange-400">INR</span></p>
          </div>
          <div className="w-10 h-10 bg-orange-500/10 border border-orange-500/20 rounded-xl flex items-center justify-center text-orange-500">
            <DollarSign size={20} />
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5">Withdrawal Amount (INR)</label>
            <input type="number" step="0.01" value={amount} onChange={e => setAmount(e.target.value)} required
                   className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 font-bold focus:outline-none focus:ring-1 focus:ring-orange-500 transition" placeholder="e.g. 5000.00" />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5">Beneficiary Real Name</label>
            <input type="text" value={accountName} onChange={e => setAccountName(e.target.value)} required
                   className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 focus:outline-none focus:ring-1 focus:ring-orange-500 transition" placeholder="e.g. John Doe" />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5">Bank Account Number</label>
              <input type="text" value={accountNumber} onChange={e => setAccountNumber(e.target.value)} required
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 font-mono focus:outline-none focus:ring-1 focus:ring-orange-500 transition" placeholder="e.g. 5010048392120" />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5">IFSC Routing Code</label>
              <input type="text" value={ifscCode} onChange={e => setIfscCode(e.target.value)} required
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 font-mono focus:outline-none focus:ring-1 focus:ring-orange-500 transition" placeholder="e.g. HDFC0000001" />
            </div>
          </div>

          <button type="submit" disabled={loading}
                  class="w-full bg-orange-500 hover:bg-orange-600 font-bold py-3.5 px-4 rounded-xl text-white transition shadow-lg shadow-orange-500/10 flex justify-center items-center space-x-2 mt-2">
            {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>Process Payout Request</span>}
          </button>
        </form>
      </div>
    </div>
  );
}

function MerchantAPIKeys() {
  const [creds, setCreds] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showSecret, setShowSecret] = useState(false);
  const [showRegenModal, setShowRegenModal] = useState(false);

  const fetchKeys = async () => {
    setLoading(true);
    try {
      const data = await api.get('/merchant/api-credentials');
      setCreds(data);
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchKeys();
  }, []);

  const handleCopy = (text, label) => {
    navigator.clipboard.writeText(text);
    notify(`${label} copied to clipboard!`);
  };

  const handleRegenerate = async () => {
    try {
      const data = await api.post('/merchant/api-credentials/regenerate');
      setCreds(data);
      setShowSecret(true);
      setShowRegenModal(false);
      notify('API Secret regenerated successfully! Update your web servers.');
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="animate-spin text-orange-500" size={32} />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm space-y-6">
        <div>
          <h3 className="font-bold text-slate-800 text-lg mb-1.5">API Integration Keys</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Use these credentials to authenticate public API payments on your web servers. Keep the api_secret strictly confidential.
          </p>
        </div>

        {/* API Key box */}
        <div className="space-y-4">
          <div className="border border-slate-200 rounded-xl p-4.5 bg-slate-50 flex justify-between items-center">
            <div>
              <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">X-Api-Key</p>
              <p className="font-mono text-sm text-slate-800 font-semibold mt-1">{creds.api_key}</p>
            </div>
            <button onClick={() => handleCopy(creds.api_key, 'API Key')}
                    className="p-2 border border-slate-200 rounded-lg hover:bg-white transition text-slate-500"><Copy size={16} /></button>
          </div>

          {/* API Secret box */}
          <div className="border border-slate-200 rounded-xl p-4.5 bg-slate-50 flex justify-between items-center">
            <div className="flex-1 mr-4">
              <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">X-Api-Secret</p>
              <p className="font-mono text-sm text-slate-800 font-semibold mt-1 truncate">
                {showSecret ? creds.actual_secret : creds.api_secret}
              </p>
            </div>
            
            <div className="flex space-x-2 flex-shrink-0">
              <button onClick={() => setShowSecret(!showSecret)}
                      className="px-3 py-1.5 border border-slate-200 text-xs font-semibold rounded-lg hover:bg-white transition text-slate-600">
                {showSecret ? 'Hide' : 'Reveal'}
              </button>
              
              <button onClick={() => handleCopy(showSecret ? creds.actual_secret : creds.api_secret, 'API Secret')}
                      className="p-2 border border-slate-200 rounded-lg hover:bg-white transition text-slate-500"><Copy size={16} /></button>
            </div>
          </div>
        </div>

        {/* Regenerate Trigger */}
        <div className="border border-red-100 rounded-xl p-4.5 bg-red-50/50 flex flex-col md:flex-row justify-between items-start md:items-center space-y-4 md:space-y-0">
          <div>
            <p className="text-xs font-bold text-red-700">Regenerate Gateway Secret</p>
            <p className="text-[11px] text-red-500 leading-relaxed mt-0.5">This will invalidate your current api_secret. Outgoing website integrations will fail immediately until updated.</p>
          </div>
          <button onClick={() => setShowRegenModal(true)}
                  className="bg-red-600 hover:bg-red-700 text-white font-bold text-xs px-4 py-2.5 rounded-lg transition whitespace-nowrap">
            Regenerate Secret
          </button>
        </div>
      </div>

      {/* Confirmation Modal */}
      {showRegenModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-slate-950/40 backdrop-blur-sm" onClick={() => setShowRegenModal(false)}></div>
          <div className="bg-white border border-slate-200 rounded-2xl p-6 max-w-sm w-full relative z-10 shadow-2xl space-y-4">
            <h4 className="font-bold text-slate-800 text-base">Are you absolutely sure?</h4>
            <p className="text-xs text-slate-500 leading-relaxed">
              Regenerating the API Secret will break active integrations. All new signed requests made using the old secret will be rejected by the WatchPay engine.
            </p>
            <div className="flex space-x-3 pt-2">
              <button onClick={() => setShowRegenModal(false)}
                      className="flex-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold py-2.5 rounded-lg text-xs transition">Cancel</button>
              <button onClick={handleRegenerate}
                      className="flex-1 bg-red-600 hover:bg-red-700 text-white font-bold py-2.5 rounded-lg text-xs transition">Confirm Regenerate</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function MerchantIntegrationGuide() {
  const [activeTab, setActiveTab] = useState('spec');
  const { lang } = useLang();
  const origin = window.location.origin;

  const codesZh = {
    python: `import hashlib
import requests

api_key = "您的_API_KEY"
api_secret = "您的_API_SECRET"

# 准备请求参数
params = {
    "merchant_order_id": "ORDER_1001",
    "amount": "200.00",
    "user_name": "客户A",
    "notify_url": "https://yourwebsite.com/api/callback",
    "currency": "INR",
    "ext": "passthrough"
}

# 签名生成函数（按 ASCII 升序排列键值对）
def generate_signature(data, secret):
    # 排除空值与 sign 字段
    filtered = {k: v for k, v in data.items() if k != 'sign' and v is not None and str(v).strip() != ''}
    sorted_keys = sorted(filtered.keys())
    joined = "&".join(f"{k}={filtered[k]}" for k in sorted_keys)
    string_to_sign = f"{joined}&key={secret}"
    return hashlib.sha256(string_to_sign.encode()).hexdigest().lower()

# 生成并写入签名
params['sign'] = generate_signature(params, api_secret)

headers = {
    "X-Api-Key": api_key,
    "X-Api-Secret": api_secret,
    "Content-Type": "application/json"
}

# 调用万付通平台创建代收订单接口
response = requests.post("${origin}/api/v1/pay/create", json=params, headers=headers)
print(response.json())`,
    curl: `# 调用万付通平台创建代收订单接口
curl -X POST ${origin}/api/v1/pay/create \\
  -H "X-Api-Key: 您的_API_KEY" \\
  -H "X-Api-Secret: 您的_API_SECRET" \\
  -H "Content-Type: application/json" \\
  -d '{
    "merchant_order_id": "ORDER_10132",
    "amount": "100.00",
    "user_name": "客户A",
    "notify_url": "https://yourserver.com/callback",
    "sign": "01dc6c13ed244e561854b861b73e2bd4964949580f3e77459cf1a7d89b592b"
  }'`,
    js: `const axios = require('axios');
const crypto = require('crypto');

const apiKey = "您的_API_KEY";
const apiSecret = "您的_API_SECRET";

// 准备请求参数
const payload = {
  merchant_order_id: "ORDER_5548",
  amount: "350.00",
  user_name: "客户A",
  notify_url: "https://yourwebsite.com/webhook",
};

// 生成 SHA256 签名（按 ASCII 升序排列）
const signParams = {...payload};
const sortedKeys = Object.keys(signParams).sort();
const joined = sortedKeys.map(k => \`\${k}=\${signParams[k]}\`).join('&');
const stringToSign = \`\${joined}&key=\${apiSecret}\`;
const signature = crypto.createHash('sha256').update(stringToSign).digest('hex').toLowerCase();

payload.sign = signature;

// 发送创建代收订单请求
axios.post('${origin}/api/v1/pay/create', payload, {
  headers: {
    'X-Api-Key': apiKey,
    'X-Api-Secret': apiSecret
  }
}).then(res => console.log(res.data));`,
    php: `<?php
$apiKey = "您的_API_KEY";
$apiSecret = "您的_API_SECRET";

// 准备请求参数
$params = [
    "merchant_order_id" => "MCH_ORDER_" . time(),
    "amount" => "200.00",
    "user_name" => "客户A",
    "notify_url" => "https://yourwebsite.com/api/callback.php",
    "redirect_url" => "https://yourwebsite.com/success.php",
    "currency" => "INR",
    "ext" => "billing_metadata"
];

// 签名生成函数（按 ASCII 升序排列键值对）
function generate_signature($data, $secret) {
    // 1. 排除空值与 sign 字段
    $filtered = array_filter($data, function($val, $key) {
        return $key !== 'sign' && $val !== null && trim($val) !== '';
    }, ARRAY_FILTER_USE_BOTH);

    // 2. 按键名 ASCII 升序排列
    ksort($filtered);

    // 3. 拼接 key=value
    $pairs = [];
    foreach ($filtered as $key => $val) {
        $pairs[] = "$key=$val";
    }
    $joined = implode("&", $pairs);

    // 4. 追加平台密钥
    $string_to_sign = $joined . "&key=" . $secret;

    // 5. 生成小写 SHA256 哈希
    return strtolower(hash("sha256", $string_to_sign));
}

// 生成签名并加入参数
$params['sign'] = generate_signature($params, $apiSecret);

$url = "${origin}/api/v1/pay/create";
$payload = json_encode($params);

// 使用 cURL 发送 POST 请求
$ch = curl_init($url);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_POST, true);
curl_setopt($ch, CURLOPT_POSTFIELDS, $payload);
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    "X-Api-Key: " . $apiKey,
    "X-Api-Secret: " . $apiSecret,
    "Content-Type: application/json"
]);

$response = curl_exec($ch);
if (curl_errno($ch)) {
    echo "连接错误: " . curl_error($ch);
} else {
    $resData = json_decode($response, true);
    print_r($resData);
}
curl_close($ch);
?>`
  };

  const codesEn = {
    python: `import hashlib
import requests

api_key = "YOUR_API_KEY"
api_secret = "YOUR_API_SECRET"

# Prepare request payload parameters
params = {
    "merchant_order_id": "ORDER_1001",
    "amount": "200.00",
    "user_name": "Customer A",
    "notify_url": "https://yourwebsite.com/api/callback",
    "currency": "INR",
    "ext": "passthrough"
}

# Sign helper function (ASCII sorted key-value mapping)
def generate_signature(data, secret):
    # Exclude None, empty values, and 'sign'
    filtered = {k: v for k, v in data.items() if k != 'sign' and v is not None and str(v).strip() != ''}
    sorted_keys = sorted(filtered.keys())
    joined = "&".join(f"{k}={filtered[k]}" for k in sorted_keys)
    string_to_sign = f"{joined}&key={secret}"
    return hashlib.sha256(string_to_sign.encode()).hexdigest().lower()

# Generate and inject signature
params['sign'] = generate_signature(params, api_secret)

headers = {
    "X-Api-Key": api_key,
    "X-Api-Secret": api_secret,
    "Content-Type": "application/json"
}

# Call WatchPay API to create a pay-in order
response = requests.post("${origin}/api/v1/pay/create", json=params, headers=headers)
print(response.json())`,
    curl: `# Call WatchPay API to create a pay-in order
curl -X POST ${origin}/api/v1/pay/create \\
  -H "X-Api-Key: YOUR_API_KEY" \\
  -H "X-Api-Secret: YOUR_API_SECRET" \\
  -H "Content-Type: application/json" \\
  -d '{
    "merchant_order_id": "ORDER_10132",
    "amount": "100.00",
    "user_name": "Customer A",
    "notify_url": "https://yourserver.com/callback",
    "sign": "01dc6c13ed244e561854b861b73e2bd4964949580f3e77459cf1a7d89b592b"
  }'`,
    js: `const axios = require('axios');
const crypto = require('crypto');

const apiKey = "YOUR_API_KEY";
const apiSecret = "YOUR_API_SECRET";

// Prepare request payload
const payload = {
  merchant_order_id: "ORDER_5548",
  amount: "350.00",
  user_name: "Customer A",
  notify_url: "https://yourwebsite.com/webhook",
};

// Generate SHA256 signature (ASCII ascending key order)
const signParams = {...payload};
const sortedKeys = Object.keys(signParams).sort();
const joined = sortedKeys.map(k => \`\${k}=\${signParams[k]}\`).join('&');
const stringToSign = \`\${joined}&key=\${apiSecret}\`;
const signature = crypto.createHash('sha256').update(stringToSign).digest('hex').toLowerCase();

payload.sign = signature;

// Send pay-in creation request to WatchPay
axios.post('${origin}/api/v1/pay/create', payload, {
  headers: {
    'X-Api-Key': apiKey,
    'X-Api-Secret': apiSecret
  }
}).then(res => console.log(res.data));`,
    php: `<?php
$apiKey = "YOUR_API_KEY";
$apiSecret = "YOUR_API_SECRET";

// Prepare payload parameters
$params = [
    "merchant_order_id" => "MCH_ORDER_" . time(),
    "amount" => "200.00",
    "user_name" => "Customer A",
    "notify_url" => "https://yourwebsite.com/api/callback.php",
    "redirect_url" => "https://yourwebsite.com/success.php",
    "currency" => "INR",
    "ext" => "billing_metadata"
];

// Sign helper function (ASCII sorted key-value mapping)
function generate_signature($data, $secret) {
    // 1. Exclude null, empty values, and 'sign'
    $filtered = array_filter($data, function($val, $key) {
        return $key !== 'sign' && $val !== null && trim($val) !== '';
    }, ARRAY_FILTER_USE_BOTH);

    // 2. Sort keys alphabetically (ASCII ascending)
    ksort($filtered);

    // 3. Concatenate key=value pairs
    $pairs = [];
    foreach ($filtered as $key => $val) {
        $pairs[] = "$key=$val";
    }
    $joined = implode("&", $pairs);

    // 4. Append platform secret key
    $string_to_sign = $joined . "&key=" . $secret;

    // 5. Return lowercase SHA256 hex digest
    return strtolower(hash("sha256", $string_to_sign));
}

// Generate signature and attach to payload
$params['sign'] = generate_signature($params, $apiSecret);

$url = "${origin}/api/v1/pay/create";
$payload = json_encode($params);

// Send POST request using PHP cURL
$ch = curl_init($url);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_POST, true);
curl_setopt($ch, CURLOPT_POSTFIELDS, $payload);
curl_setopt($ch, CURLOPT_HTTPHEADER, [
    "X-Api-Key: " . $apiKey,
    "X-Api-Secret: " . $apiSecret,
    "Content-Type: application/json"
]);

$response = curl_exec($ch);
if (curl_errno($ch)) {
    echo "Connection Error: " . curl_error($ch);
} else {
    $resData = json_decode($response, true);
    print_r($resData);
}
curl_close($ch);
?>`,
    spec: `============================================================
WatchPay (watchpay.cc) 完整支付网关接入规范（可直接复制到新项目或 Antigravity）
============================================================
Base URL: ${origin}

【1. 公共请求头 (所有接口必传)】
Content-Type: application/json
X-Api-Key: <您的 API Key>
X-Api-Secret: <您的 API Secret>

【2. SHA256 签名规则 (所有请求与回调通用)】
1. 移除参数中的 sign 字段
2. 过滤掉 null、空字符串 ''、'none'、'null'
3. 剩余参数按 key 的 ASCII 升序排列
4. 拼接为 k1=v1&k2=v2...&key=<API_SECRET>
5. 计算 SHA256 哈希并转为小写 hex 字符串，写入 sign 字段

【3. 接口列表】
1) 创建代收订单 (Pay-in Create)
   POST ${origin}/api/v1/pay/create
   参数: merchant_order_id, amount, user_name, notify_url, redirect_url(可选), currency("INR"), ext(可选), sign
   响应: { "order_id": "ORD_...", "gateway": "watchpay", "gateway_order_no": "...", "pay_url": "https://...", "amount": 200.0, "status": "PENDING" }
   说明: 请将用户重定向至 pay_url 完成支付；禁止提前给用户加款，以异步回调为准。

2) 查询代收订单 (Pay-in Query)
   POST ${origin}/api/v1/pay/query
   参数: merchant_order_id, sign

3) 提交/绑定 UTR (Bind UTR)
   POST ${origin}/api/v1/pay/bind-utr
   参数: merchant_order_id, utr, sign

4) 创建代付/提现订单 (Pay-out Create)
   POST ${origin}/api/v1/payout/create
   参数: merchant_order_id, amount, account_name, account_number, ifsc_code, notify_url, bank_code(可选), currency("INR"), ext(可选), sign
   响应: { "order_id": "WD_...", "gateway": "watchpay", "gateway_order_no": "...", "status": "PROCESSING", "amount": 500.0 }

5) 查询代付订单 (Pay-out Query)
   POST ${origin}/api/v1/payout/query
   参数: merchant_order_id, sign

【4. 异步回调通知 (Webhook -> 您的 notify_url)】
方式: POST application/json
代收回调字段: merchant_order_id, platform_order_id, amount, actual_amount, currency, status("SUCCESS"/"FAILED"), utr, ext, timestamp, sign
代付回调字段: merchant_order_id, platform_order_id, amount, currency, status("SUCCESS"/"FAILED"), utr, fail_reason, ext, timestamp, sign
安全要求:
- 必须使用您的 API_SECRET 重新计算并校验 sign（不一致返回 HTTP 400）
- 必须使用数据库事务/唯一订单号防重复加款 (idempotency)
- 处理成功后返回 HTTP 200 纯文本: success`
  };

  const codes = lang === 'zh' ? codesZh : codesEn;

  codesZh.spec = `============================================================
WatchPay (watchpay.cc) 完整支付网关接入规范（可直接复制到新项目或 Antigravity）
============================================================
Base URL: ${origin}

【1. 公共请求头 (所有接口必传)】
Content-Type: application/json
X-Api-Key: <您的 API Key>
X-Api-Secret: <您的 API Secret>

【2. SHA256 签名规则 (所有请求与回调通用)】
1. 移除参数中的 sign 字段
2. 过滤掉 null、空字符串 ''、'none'、'null'
3. 剩余参数按 key 的 ASCII 升序排列
4. 拼接为 k1=v1&k2=v2...&key=<API_SECRET>
5. 计算 SHA256 哈希并转为小写 hex 字符串，写入 sign 字段

【3. 接口列表】
1) 创建代收订单 (Pay-in Create)
   POST ${origin}/api/v1/pay/create
   参数: merchant_order_id, amount, user_name, notify_url, redirect_url(可选), currency("INR"), ext(可选), sign
   响应: { "order_id": "ORD_...", "gateway": "watchpay", "gateway_order_no": "...", "pay_url": "https://...", "amount": 200.0, "status": "PENDING" }
   说明: 请将用户重定向至 pay_url 完成支付；禁止提前给用户加款，以异步回调为准。

2) 查询代收订单 (Pay-in Query)
   POST ${origin}/api/v1/pay/query
   参数: merchant_order_id, sign

3) 提交/绑定 UTR (Bind UTR)
   POST ${origin}/api/v1/pay/bind-utr
   参数: merchant_order_id, utr, sign

4) 创建代付/提现订单 (Pay-out Create)
   POST ${origin}/api/v1/payout/create
   参数: merchant_order_id, amount, account_name, account_number, ifsc_code, notify_url, bank_code(可选), currency("INR"), ext(可选), sign
   响应: { "order_id": "WD_...", "gateway": "watchpay", "gateway_order_no": "...", "status": "PROCESSING", "amount": 500.0 }

5) 查询代付订单 (Pay-out Query)
   POST ${origin}/api/v1/payout/query
   参数: merchant_order_id, sign

【4. 异步回调通知 (Webhook -> 您的 notify_url)】
方式: POST application/json
代收回调字段: merchant_order_id, platform_order_id, amount, actual_amount, currency, status("SUCCESS"/"FAILED"), utr, ext, timestamp, sign
代付回调字段: merchant_order_id, platform_order_id, amount, currency, status("SUCCESS"/"FAILED"), utr, fail_reason, ext, timestamp, sign
安全要求:
- 必须使用您的 API_SECRET 重新计算并校验 sign（不一致返回 HTTP 400）
- 必须使用数据库事务/唯一订单号防重复加款 (idempotency)
- 处理成功后返回 HTTP 200 纯文本: success`;

  codesEn.spec = `============================================================
WatchPay (watchpay.cc) Complete Payment Gateway Integration Spec
(Ready to paste directly into another project or Antigravity)
============================================================
Base URL: ${origin}

[1. Required Request Headers (ALL endpoints)]
Content-Type: application/json
X-Api-Key: <YOUR_API_KEY>
X-Api-Secret: <YOUR_API_SECRET>

[2. Exact SHA256 Signature Algorithm (Requests & Webhooks)]
1. Remove the 'sign' key from parameters
2. Exclude null, empty string '', 'none', and 'null' values
3. Sort remaining keys alphabetically (ASCII ascending)
4. Join as key1=value1&key2=value2...&key=<API_SECRET>
5. Compute SHA256 hash and convert to lowercase hex -> assign to 'sign'

[3. All Available Endpoints]
1) Create Deposit / Pay-in Order
   POST ${origin}/api/v1/pay/create
   Body: { merchant_order_id, amount, user_name, notify_url, redirect_url (optional), currency ("INR"), ext (optional), sign }
   Response (201): { "order_id": "ORD_...", "gateway": "watchpay", "gateway_order_no": "...", "pay_url": "https://...", "amount": 200.0, "status": "PENDING" }
   Note: Redirect the customer to pay_url. Never credit wallet until verified by webhook/query.

2) Query Deposit Order Status
   POST ${origin}/api/v1/pay/query
   Body: { merchant_order_id, sign }

3) Bind / Submit UTR for Pending Deposit
   POST ${origin}/api/v1/pay/bind-utr
   Body: { merchant_order_id, utr, sign }

4) Create Withdrawal / Pay-out Order
   POST ${origin}/api/v1/payout/create
   Body: { merchant_order_id, amount, account_name, account_number, ifsc_code, notify_url, bank_code (optional), currency ("INR"), ext (optional), sign }
   Response (201): { "order_id": "WD_...", "gateway": "watchpay", "gateway_order_no": "...", "status": "PROCESSING", "amount": 500.0 }

5) Query Withdrawal Order Status
   POST ${origin}/api/v1/payout/query
   Body: { merchant_order_id, sign }

[4. Outbound Webhook Callback (WatchPay -> Your notify_url)]
Method: POST application/json
Deposit payload: { merchant_order_id, platform_order_id, amount, actual_amount, currency, status ("SUCCESS"|"FAILED"), utr, ext, timestamp, sign }
Payout payload:  { merchant_order_id, platform_order_id, amount, currency, status ("SUCCESS"|"FAILED"), utr, fail_reason, ext, timestamp, sign }
Security Requirements:
- Strictly verify 'sign' using your API_SECRET (reject invalid sign with HTTP 400)
- Enforce atomic DB idempotency so duplicate callbacks never double-credit
- Return exact HTTP 200 plain-text body: success`;

  const handleCopy = () => {
    navigator.clipboard.writeText(codes[activeTab]);
    notify(lang === 'zh' ? '代码模板已复制！' : 'Code template copied!');
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="bg-white border border-slate-200 p-4 sm:p-6 rounded-2xl shadow-sm space-y-5">
        <div>
          <h3 className="font-bold text-slate-800 text-lg mb-1.5">Developer Integration Guide</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Integrate the WatchPay gateway public API. Generate SHA256 signatures for security and pass API headers on each outbound transaction.
          </p>
        </div>

        {/* Tabs selector */}
        <div className="border-b border-slate-200 flex flex-col sm:flex-row sm:justify-between sm:items-center gap-2 bg-slate-50 px-3 sm:px-4 py-2 rounded-xl">
          <div className="flex flex-wrap gap-1.5">
            {['spec', 'python', 'curl', 'js', 'php'].map((tab) => (
              <button key={tab} onClick={() => setActiveTab(tab)}
                      className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition cursor-pointer ${
                        activeTab === tab ? 'bg-orange-500 text-white shadow-md' : 'text-slate-600 hover:bg-slate-200/70'
                      }`}>
                {tab === 'spec'
                  ? (lang === 'zh' ? '完整对接文档' : 'Full Spec / Prompt')
                  : tab === 'js'
                    ? (lang === 'zh' ? '节点脚本' : 'Node.js')
                    : tab === 'php'
                      ? (lang === 'zh' ? '网页后端' : 'PHP')
                      : tab === 'python'
                        ? (lang === 'zh' ? '派森接口' : 'Python')
                        : (lang === 'zh' ? '命令行请求' : 'cURL')}
              </button>
            ))}
          </div>
          
          <button onClick={handleCopy}
                  className="flex items-center justify-center space-x-1.5 border border-slate-200 bg-white hover:bg-slate-50 text-slate-700 text-xs px-3 py-1.5 rounded-lg shadow-sm font-semibold transition cursor-pointer flex-shrink-0">
            <Copy size={13} />
            <span>{lang === 'zh' ? '复制全部内容' : 'Copy Template'}</span>
          </button>
        </div>

        {/* Code / Spec display */}
        <pre className="bg-slate-900 text-green-400 p-4 sm:p-5 rounded-2xl font-mono text-[11px] sm:text-xs leading-relaxed overflow-x-auto border border-slate-800 shadow-inner max-h-[540px] whitespace-pre-wrap break-words">
          {codes[activeTab]}
        </pre>

        {/* Quick Endpoints Summary Table */}
        <div className="border border-slate-200 rounded-xl overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200">
              <tr>
                <th className="px-4 py-2.5">{lang === 'zh' ? '功能' : 'Feature'}</th>
                <th className="px-4 py-2.5">{lang === 'zh' ? '接口地址' : 'Endpoint'}</th>
                <th className="px-4 py-2.5">{lang === 'zh' ? '方式' : 'Method'}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-mono text-[11px]">
              <tr><td className="px-4 py-2 font-sans font-medium text-slate-700">{lang === 'zh' ? '创建代收' : 'Create Deposit'}</td><td className="px-4 py-2 text-indigo-600">/api/v1/pay/create</td><td className="px-4 py-2 font-bold text-emerald-600">POST</td></tr>
              <tr><td className="px-4 py-2 font-sans font-medium text-slate-700">{lang === 'zh' ? '查询代收' : 'Query Deposit'}</td><td className="px-4 py-2 text-indigo-600">/api/v1/pay/query</td><td className="px-4 py-2 font-bold text-emerald-600">POST</td></tr>
              <tr><td className="px-4 py-2 font-sans font-medium text-slate-700">{lang === 'zh' ? '绑定流水号' : 'Bind UTR'}</td><td className="px-4 py-2 text-indigo-600">/api/v1/pay/bind-utr</td><td className="px-4 py-2 font-bold text-emerald-600">POST</td></tr>
              <tr><td className="px-4 py-2 font-sans font-medium text-slate-700">{lang === 'zh' ? '创建代付' : 'Create Payout'}</td><td className="px-4 py-2 text-indigo-600">/api/v1/payout/create</td><td className="px-4 py-2 font-bold text-emerald-600">POST</td></tr>
              <tr><td className="px-4 py-2 font-sans font-medium text-slate-700">{lang === 'zh' ? '查询代付' : 'Query Payout'}</td><td className="px-4 py-2 text-indigo-600">/api/v1/payout/query</td><td className="px-4 py-2 font-bold text-emerald-600">POST</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}


function MerchantSecuritySettings() {
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [totpCode, setTotpCode] = useState('');
  const [loading, setLoading] = useState(false);

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      notify('New password and confirmation password do not match', 'error');
      return;
    }

    // Client-side strength check
    const passwordRegex = /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\/`~';]).{8,}$/;
    if (!passwordRegex.test(newPassword)) {
      notify('Password must be at least 8 characters long, contain an uppercase letter, a lowercase letter, a number, and a special character.', 'error');
      return;
    }

    setLoading(true);
    try {
      await api.post('/merchant/auth/password/change', {
        old_password: oldPassword,
        new_password: newPassword,
        confirm_password: confirmPassword,
        code: totpCode
      });
      notify('Password changed successfully!');
      setOldPassword('');
      setNewPassword('');
      setConfirmPassword('');
      setTotpCode('');
    } catch (err) {
      notify(err.message || 'Password change failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm space-y-6">
        <div>
          <h3 className="font-bold text-slate-800 text-lg mb-1">Security & Authenticator Settings</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Manage your account login credentials and Google Authenticator 2FA settings.
          </p>
        </div>

        {/* 2FA Status Widget */}
        <div className="border border-slate-200 rounded-xl p-4.5 bg-slate-50 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-green-500/10 border border-green-500/20 rounded-xl flex items-center justify-center text-green-600">
              <Shield size={20} />
            </div>
            <div>
              <p className="text-xs font-bold text-slate-850">Google 2FA Status</p>
              <p className="text-[11px] text-slate-500 mt-0.5">Mandatory Google Authenticator security is enabled on this account.</p>
            </div>
          </div>
          <span className="bg-green-100 border border-green-200 text-green-700 text-[10px] font-bold px-3 py-1.5 rounded-full select-none">
            ACTIVE & SECURE
          </span>
        </div>

        {/* Password change form */}
        <div className="border-t border-slate-100 pt-5">
          <h4 className="font-bold text-slate-800 text-sm mb-4">Change Account Password</h4>
          
          <form onSubmit={handlePasswordChange} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-500 mb-1.5">Current Password</label>
              <input type="password" value={oldPassword} onChange={e => setOldPassword(e.target.value)} required
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 focus:outline-none focus:ring-1 focus:ring-orange-500 text-xs transition animate-none" placeholder="Enter your current password" />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-550 mb-1.5">New Password</label>
                <input type="password" value={newPassword} onChange={e => setNewPassword(e.target.value)} required
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 focus:outline-none focus:ring-1 focus:ring-orange-500 text-xs transition animate-none" placeholder="New strong password" />
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-550 mb-1.5">Confirm New Password</label>
                <input type="password" value={confirmPassword} onChange={e => setConfirmPassword(e.target.value)} required
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-800 focus:outline-none focus:ring-1 focus:ring-orange-500 text-xs transition animate-none" placeholder="Confirm new password" />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-slate-550 mb-1.5">Google Authenticator Code</label>
              <input type="text" maxLength={6} value={totpCode} onChange={e => setTotpCode(e.target.value)} required
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-slate-850 font-mono tracking-widest text-center text-sm focus:outline-none focus:ring-1 focus:ring-orange-500 transition animate-none" placeholder="000000" />
            </div>

            <button type="submit" disabled={loading}
                    className="w-full bg-orange-500 hover:bg-orange-600 font-bold py-3.5 px-4 rounded-xl text-white transition shadow-lg shadow-orange-500/10 flex justify-center items-center space-x-2 mt-2">
              {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>Update Account Password</span>}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}


// =====================================================================
// 5. SUPER ADMIN PLATFORM PANEL LAYOUT & VIEWS
// =====================================================================

function AdminLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  useEffect(() => {
    document.title = 'WatchPay | Admin Console';
    document.documentElement.lang = 'en';
    if (!localStorage.getItem('paynex_access_token') || !localStorage.getItem('paynex_is_admin')) {
      navigate('/wp-ctrl-8x4k/login');
    }
  }, [navigate]);

  useEffect(() => {
    // Auto close sidebar when route changes on mobile
    setMobileMenuOpen(false);
  }, [location.pathname]);

  const handleLogout = () => {
    api.logout();
    notify('Logged out from admin console!');
    navigate('/admin/login');
  };

  const adminNavItems = [
    { label: 'Dashboard', path: '/wp-ctrl-8x4k/dashboard', icon: <LayoutDashboard size={18} /> },
    { label: 'Merchants (CRUD)', path: '/wp-ctrl-8x4k/merchants', icon: <Users size={18} /> },
    { label: 'All Deposits', path: '/wp-ctrl-8x4k/deposits', icon: <ArrowDownLeft size={18} /> },
    { label: 'All Withdrawals', path: '/wp-ctrl-8x4k/withdrawals', icon: <ArrowUpRight size={18} /> },
    { label: 'Platform settings', path: '/wp-ctrl-8x4k/settings', icon: <Settings size={18} /> },
  ];

  const renderSidebarContent = () => (
    <>
      <div>
        {/* Logo */}
        <div className="p-6 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center font-bold text-white text-lg">W</div>
            <span className="text-lg font-bold tracking-tight text-white font-mono">WATCH<span className="text-orange-500">PAY</span></span>
          </div>
          {/* Mobile close button */}
          <button onClick={() => setMobileMenuOpen(false)} className="md:hidden text-slate-450 hover:text-white transition-colors">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="p-4 bg-slate-950/40 border-b border-slate-800/50">
          <p className="text-[10px] text-slate-500 font-semibold tracking-widest uppercase">Admin Profile</p>
          <p className="text-sm font-semibold text-white truncate mt-0.5">Platform Owner</p>
          <p className="text-xs text-indigo-400 font-mono mt-0.5">Role: Superuser</p>
        </div>

        {/* Navigation Links */}
        <nav className="p-4 space-y-1.5">
          {adminNavItems.map((item, idx) => {
            const active = location.pathname === item.path;
            return (
              <Link key={idx} to={item.path}
                    className={`flex items-center space-x-3 px-3.5 py-3 rounded-xl text-sm font-medium transition-all ${active ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-600/10' : 'hover:bg-slate-800/80 hover:text-white'}`}>
                {item.icon}
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Logout */}
      <div className="p-4 border-t border-slate-850">
        <button onClick={handleLogout}
                className="flex items-center space-x-3 w-full px-3.5 py-3 rounded-xl text-sm font-medium text-slate-400 hover:bg-slate-850 hover:text-red-400 transition">
          <LogOut size={18} />
          <span>Exit Console</span>
        </button>
      </div>
    </>
  );

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Sidebar Desktop: Dark Indigo */}
      <aside className="hidden md:flex w-64 bg-slate-900 text-slate-300 flex-col justify-between flex-shrink-0 shadow-xl border-r border-slate-800">
        {renderSidebarContent()}
      </aside>

      {/* Sidebar Mobile Overlay/Drawer */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          {/* Backdrop */}
          <div className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm transition-opacity" onClick={() => setMobileMenuOpen(false)}></div>
          {/* Panel */}
          <aside className="relative flex w-64 bg-slate-900 text-slate-300 flex-col justify-between shadow-2xl z-50 animate-slide-in">
            {renderSidebarContent()}
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <main className="flex-grow flex flex-col min-h-screen overflow-y-auto w-full">
        {/* Header */}
        <header className="bg-white border-b border-slate-200 h-16 flex items-center justify-between px-4 md:px-8 py-4 flex-shrink-0">
          <div className="flex items-center">
            {/* Hamburger Trigger */}
            <button onClick={() => setMobileMenuOpen(true)}
                    className="md:hidden mr-3 p-1.5 rounded-lg bg-slate-50 border border-slate-200 text-slate-650 hover:bg-slate-100 transition">
              <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>
            <h2 className="text-base md:text-lg font-bold text-slate-800 truncate">
              {adminNavItems.find(item => item.path === location.pathname)?.label || 'Platform Admin'}
            </h2>
          </div>
          
          <div className="flex items-center space-x-2 md:space-x-4">
            <span className="hidden sm:inline-block text-[10px] md:text-xs font-semibold uppercase tracking-wider text-slate-400 bg-slate-100 px-3 py-1.5 rounded-full border border-slate-200">Super Admin</span>
            <div className="w-8 h-8 md:w-9 md:h-9 bg-indigo-100 border border-indigo-200 rounded-full flex items-center justify-center text-indigo-600 font-bold text-sm">A</div>
          </div>
        </header>

        {/* Content */}
        <div className="p-4 md:p-8 flex-grow">
          <Routes>
            <Route path="dashboard" element={<AdminDashboard />} />
            <Route path="merchants" element={<AdminMerchants />} />
            <Route path="deposits" element={<AdminDeposits />} />
            <Route path="withdrawals" element={<AdminWithdrawals />} />
            <Route path="settings" element={<AdminSettings />} />
            <Route path="*" element={<Navigate to="dashboard" />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}


// =====================================================================
// SUPER ADMIN SUB-VIEWS
// =====================================================================

function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [diagLogs, setDiagLogs] = useState([]);
  const [testingConn, setTestingConn] = useState(false);
  const [showDiagModal, setShowDiagModal] = useState(false);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const data = await api.get('/admin-api/dashboard');
        setStats(data);
      } catch (err) {
        notify(err.message, 'error');
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  const runDiagnostics = async () => {
    setTestingConn(true);
    setDiagLogs([]);
    setShowDiagModal(true);
    try {
      const res = await api.post('/admin-api/rspay/test-connection');
      setDiagLogs(res.logs || ['Diagnostics finished without output.']);
    } catch (err) {
      setDiagLogs([`[ERROR] Failed to execute diagnostic request: ${err.message}`]);
    } finally {
      setTestingConn(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="animate-spin text-indigo-600" size={32} />
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="bg-white border border-slate-200 p-8 rounded-2xl text-center text-slate-500 shadow-sm max-w-lg mx-auto mt-12 space-y-4">
        <div className="w-12 h-12 bg-red-100 border border-red-200 rounded-full flex items-center justify-center text-red-600 mx-auto">
          <AlertCircle size={24} />
        </div>
        <h4 className="font-bold text-slate-800 text-lg">Unable to Load Platform Statistics</h4>
        <p className="text-xs text-slate-400 leading-relaxed max-w-sm mx-auto">
          The server took too long to query the upstream payment processor (WatchPay) or returned a gateway timeout error. Verify your WatchPay API Credentials in Platform Settings.
        </p>
        <div className="pt-2 flex justify-center space-x-3">
          <Link to="/wp-ctrl-8x4k/settings" className="bg-slate-800 hover:bg-slate-700 text-white text-xs px-4 py-2.5 rounded-xl font-semibold transition">
            Go to Settings
          </Link>
          <button onClick={() => window.location.reload()} 
                  className="bg-indigo-600 hover:bg-indigo-750 text-white text-xs px-4 py-2.5 rounded-xl font-semibold transition flex items-center space-x-1.5">
            <RefreshCw size={12} />
            <span>Reload Page</span>
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Platform Aggregations Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm hover:shadow-md transition">
          <span className="text-xs font-semibold text-slate-400 tracking-wider uppercase">Active Clients</span>
          <h3 className="text-3xl font-extrabold text-slate-800 mt-2">{stats.active_merchants} <span className="text-sm font-semibold text-slate-400">/ {stats.total_merchants} total</span></h3>
          <p className="text-[10px] text-green-600 font-semibold mt-1">Client companies active</p>
        </div>
        <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm hover:shadow-md transition">
          <span className="text-xs font-semibold text-slate-400 tracking-wider uppercase">Transaction Volume Today</span>
          <h3 className="text-3xl font-extrabold text-slate-800 mt-2">{stats.volume_today.toFixed(2)} <span className="text-sm font-semibold text-slate-500">INR</span></h3>
          <p className="text-[10px] text-indigo-600 font-semibold mt-1">Daily aggregated collect</p>
        </div>
        <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm hover:shadow-md transition">
          <span className="text-xs font-semibold text-slate-400 tracking-wider uppercase">Volume This Month</span>
          <h3 className="text-3xl font-extrabold text-slate-800 mt-2">{stats.volume_month.toFixed(2)} <span className="text-sm font-semibold text-slate-500">INR</span></h3>
          <p className="text-[10px] text-slate-400 mt-1">Aggregate monthly rollups</p>
        </div>
        <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm hover:shadow-md transition">
          <span className="text-xs font-semibold text-slate-400 tracking-wider uppercase">Aggregate Wallet Balance</span>
          <h3 className="text-3xl font-extrabold text-slate-800 mt-2">
            {(stats.rspay_balance.available + stats.rspay_balance.pending).toFixed(2)} <span className="text-sm font-semibold text-slate-500">INR</span>
          </h3>
          <p className="text-[10px] text-orange-500 font-semibold mt-1">Across all merchant ledgers</p>
        </div>
      </div>

      {/* Upstream processor status card */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-4 space-y-3 md:space-y-0">
          <h3 className="font-bold text-slate-800">Upstream Processor (WatchPay) Live Balance Monitor</h3>
          <button onClick={runDiagnostics} disabled={testingConn}
                  className="bg-orange-500 hover:bg-orange-600 text-white font-bold text-xs px-4 py-2.5 rounded-xl flex items-center space-x-2 transition shadow-lg shadow-orange-500/10">
            <Activity size={14} className={testingConn ? "animate-pulse" : ""} />
            <span>{testingConn ? "Running..." : "Test Connection Diagnostics"}</span>
          </button>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-4">
          <div className="bg-slate-50 border border-slate-100 rounded-xl p-4.5">
            <span className="text-xs text-slate-400 uppercase font-medium">Available Amount (WatchPay)</span>
            <p className="text-xl font-bold text-slate-800 mt-1">{stats.rspay_balance.available.toFixed(2)} INR</p>
          </div>

          <div className="bg-slate-50 border border-slate-100 rounded-xl p-4.5">
            <span className="text-xs text-slate-400 uppercase font-medium">Pending Amount (WatchPay)</span>
            <p className="text-xl font-bold text-slate-800 mt-1">{stats.rspay_balance.pending.toFixed(2)} INR</p>
          </div>

          <div className="bg-slate-50 border border-slate-100 rounded-xl p-4.5">
            <span className="text-xs text-slate-400 uppercase font-medium">Total Balance (WatchPay)</span>
            <p className="text-xl font-bold text-slate-800 mt-1">{stats.rspay_balance.total.toFixed(2)} INR</p>
          </div>
        </div>
        
        {stats.rspay_balance.error && (
          <div className="mt-4 border border-red-200 bg-red-50 text-red-700 text-xs px-4 py-3.5 rounded-xl flex items-start space-x-2.5">
            <AlertCircle size={16} className="text-red-500 flex-shrink-0 mt-0.5" />
            <div className="flex-1 space-y-1">
              <p className="font-bold text-red-800">Live API Integration Offline</p>
              <p className="text-[11px] leading-relaxed text-red-600 font-mono">{stats.rspay_balance.error}</p>
            </div>
          </div>
        )}
        
        {stats.rspay_balance.mode && (
          <div className="mt-5 border border-indigo-150 bg-indigo-50/50 rounded-xl px-4 py-2.5 text-xs text-indigo-700 font-medium">
            Active Integration Mode: {stats.rspay_balance.mode}
          </div>
        )}
      </div>

      {/* Diagnostics Modal */}
      {showDiagModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-slate-950/60 backdrop-blur-sm" onClick={() => setShowDiagModal(false)}></div>
          <div className="bg-slate-900 text-white border border-slate-800 rounded-2xl p-6 max-w-2xl w-full relative z-10 shadow-2xl space-y-4 flex flex-col max-h-[85vh]">
            <div className="flex justify-between items-center border-b border-slate-800 pb-3 flex-shrink-0">
              <div className="flex items-center space-x-2">
                <Activity className="text-orange-500 animate-pulse" size={18} />
                <h4 className="font-bold text-white text-base">Network & API Connection Diagnostics</h4>
              </div>
              <button onClick={() => setShowDiagModal(false)} className="text-slate-400 hover:text-white text-xl font-bold">×</button>
            </div>
            
            <div className="flex-grow overflow-y-auto bg-black border border-slate-800 rounded-xl p-4 font-mono text-xs leading-relaxed text-green-400 min-h-[280px] shadow-inner space-y-1.5 select-text">
              {diagLogs.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-48 space-y-3 text-slate-500">
                  <RefreshCw className="animate-spin text-orange-500" size={24} />
                  <span>Executing server connectivity & DNS checks...</span>
                </div>
              ) : (
                diagLogs.map((log, idx) => {
                  let styleClass = "text-green-400";
                  if (log.includes("ERROR")) styleClass = "text-red-400 font-semibold";
                  else if (log.includes("SUCCESS")) styleClass = "text-green-300 font-bold";
                  else if (log.includes("WARNING")) styleClass = "text-yellow-400";
                  return (
                    <div key={idx} className={styleClass}>
                      {log}
                    </div>
                  );
                })
              )}
            </div>
            
            <div className="flex justify-between items-center pt-2 flex-shrink-0">
              <span className="text-[10px] text-slate-500 font-mono">Tests outbound DNS, TCP port 443, SSL handshakes & signed API signatures.</span>
              <button onClick={() => setShowDiagModal(false)}
                      className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2.5 px-6 rounded-xl text-xs transition">
                Close Console
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function AdminMerchants() {
  const [merchants, setMerchants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [selectedSecret, setSelectedSecret] = useState(null); // Modal key viewer
  const [securityMerchant, setSecurityMerchant] = useState(null);
  const [securityResetPass, setSecurityResetPass] = useState('');
  const [securityForcePassChange, setSecurityForcePassChange] = useState(true);
  const [securityLoading, setSecurityLoading] = useState(false);

  // Wallet Balance Adjust & Log Modal States
  const [balanceMerchant, setBalanceMerchant] = useState(null);
  const [balanceAction, setBalanceAction] = useState('CREDIT');
  const [balanceAmount, setBalanceAmount] = useState('');
  const [balanceNote, setBalanceNote] = useState('');
  const [balanceLoading, setBalanceLoading] = useState(false);

  const [logMerchant, setLogMerchant] = useState(null);
  const [balanceLogs, setBalanceLogs] = useState([]);
  const [logsLoading, setLogsLoading] = useState(false);

  const handleOpenBalanceModal = (item) => {
    setBalanceMerchant(item);
    setBalanceAction('CREDIT');
    setBalanceAmount('');
    setBalanceNote('');
  };

  const handleAdjustBalance = async (e) => {
    e.preventDefault();
    if (!balanceMerchant) return;
    setBalanceLoading(true);
    try {
      const res = await api.post(`/admin-api/merchants/${balanceMerchant.id}/adjust-balance/`, {
        action: balanceAction,
        amount: balanceAmount,
        note: balanceNote,
      });
      notify(res.message || 'Wallet balance updated!');
      setBalanceMerchant(null);
      fetchMerchants();
    } catch (err) {
      notify(err.message || 'Failed to update wallet balance', 'error');
    } finally {
      setBalanceLoading(false);
    }
  };

  const handleOpenBalanceLogs = async (item) => {
    setLogMerchant(item);
    setBalanceLogs([]);
    setLogsLoading(true);
    try {
      const res = await api.get(`/admin-api/merchants/${item.id}/balance-logs/`);
      setBalanceLogs(res.logs || []);
    } catch (err) {
      notify(err.message || 'Failed to load balance logs', 'error');
    } finally {
      setLogsLoading(false);
    }
  };
  
  // Form fields
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [ipWhitelist, setIpWhitelist] = useState('');
  const [notifyUrl, setNotifyUrl] = useState('');
  const [redirectUrl, setRedirectUrl] = useState('');
  const [loginUser, setLoginUser] = useState('');
  const [loginPass, setLoginPass] = useState('WinpeyTempPassword123!');
  const [depositFee, setDepositFee] = useState('7.5');
  const [withdrawalFee, setWithdrawalFee] = useState('7.5');
  const [editDepositFee, setEditDepositFee] = useState('7.5');
  const [editWithdrawalFee, setEditWithdrawalFee] = useState('7.5');

  const fetchMerchants = async () => {
    setLoading(true);
    try {
      const data = await api.get('/admin-api/merchants/');
      setMerchants(data.results || data);
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMerchants();
  }, []);

  const handleToggleActive = async (item) => {
    try {
      const updated = await api.put(`/admin-api/merchants/${item.id}/`, {
        ...item,
        is_active: !item.is_active
      });
      notify(`Merchant account ${item.is_active ? 'deactivated' : 'activated'} successfully.`);
      fetchMerchants();
    } catch (err) {
      notify(err.message, 'error');
    }
  };

  const handleToggleRedFlag = async (item) => {
    try {
      const res = await api.post(`/admin-api/merchants/${item.id}/toggle-red-flag/`, {});
      notify(res.message || 'Red flag status updated.', res.is_red_flagged ? 'warning' : 'success');
      fetchMerchants();
    } catch (err) {
      notify(err.message || 'Failed to toggle red flag', 'error');
    }
  };

  const handleAddMerchant = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        name,
        email,
        phone,
        ip_whitelist: ipWhitelist,
        notify_url: notifyUrl,
        redirect_url: redirectUrl,
        deposit_fee_percent: parseFloat(depositFee),
        withdrawal_fee_percent: parseFloat(withdrawalFee),
        user: {
          username: loginUser || email,
          password: loginPass
        }
      };
      const created = await api.post('/admin-api/merchants/', payload);
      notify('New Merchant Client created successfully! User account initialized.');
      setShowAddModal(false);
      // Reveal the auto-generated api keys to the admin
      setSelectedSecret(created);
      fetchMerchants();
      
      // Reset
      setName('');
      setEmail('');
      setPhone('');
      setIpWhitelist('');
      setNotifyUrl('');
      setRedirectUrl('');
      setLoginUser('');
      setDepositFee('7.5');
      setWithdrawalFee('7.5');
    } catch (err) {
      notify(err.message || 'Failed to create merchant', 'error');
    }
  };

  const handleOpenSecurityModal = (item) => {
    setSecurityMerchant(item);
    setSecurityResetPass('');
    setSecurityForcePassChange(true);
    setEditDepositFee(item.deposit_fee_percent !== undefined ? item.deposit_fee_percent.toString() : '7.5');
    setEditWithdrawalFee(item.withdrawal_fee_percent !== undefined ? item.withdrawal_fee_percent.toString() : '7.5');
  };

  const handleSaveFees = async (e) => {
    e.preventDefault();
    if (!securityMerchant) return;
    setSecurityLoading(true);
    try {
      await api.patch(`/admin-api/merchants/${securityMerchant.id}/`, {
        deposit_fee_percent: parseFloat(editDepositFee),
        withdrawal_fee_percent: parseFloat(editWithdrawalFee)
      });
      notify('Transaction fee percentages updated successfully.');
      setSecurityMerchant(null);
      fetchMerchants();
    } catch (err) {
      notify(err.message || 'Failed to update fees', 'error');
    } finally {
      setSecurityLoading(false);
    }
  };

  const handleReset2FA = async () => {
    if (!securityMerchant || !securityMerchant.user) return;
    if (!window.confirm(`Are you sure you want to reset the Google Authenticator 2FA for merchant user "${securityMerchant.user.username}"? They will be forced to setup 2FA again on their next login.`)) {
      return;
    }
    setSecurityLoading(true);
    try {
      const response = await api.post('/admin-api/users/reset-2fa', {
        user_id: securityMerchant.user.id
      });
      notify(response.success || '2FA configuration reset successfully.');
      setSecurityMerchant(null);
    } catch (err) {
      notify(err.message || 'Failed to reset 2FA', 'error');
    } finally {
      setSecurityLoading(false);
    }
  };

  const handleResetPassword = async (e) => {
    e.preventDefault();
    if (!securityMerchant || !securityMerchant.user) return;
    if (!securityResetPass) {
      notify('Please enter a new password.', 'error');
      return;
    }
    setSecurityLoading(true);
    try {
      const response = await api.post('/admin-api/users/reset-password', {
        user_id: securityMerchant.user.id,
        new_password: securityResetPass,
        force_change: securityForcePassChange
      });
      notify(response.success || 'Password reset successfully.');
      setSecurityMerchant(null);
    } catch (err) {
      notify(err.message || 'Failed to reset password', 'error');
    } finally {
      setSecurityLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header action */}
      <div className="flex justify-between items-center">
        <p className="text-xs text-slate-400 font-medium">Manage and configure gateway client margins.</p>
        <button onClick={() => setShowAddModal(true)}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold text-xs px-4 py-2.5 rounded-xl shadow-lg shadow-indigo-600/10 flex items-center space-x-1.5">
          <Plus size={14} />
          <span>Add Merchant Client</span>
        </button>
      </div>

      {/* Grid Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-500">
            <thead className="text-xs text-slate-400 uppercase bg-slate-50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold">Client Name</th>
                <th className="px-6 py-4 font-semibold">Merchant ID</th>
                <th className="px-6 py-4 font-semibold">Email</th>
                <th className="px-6 py-4 font-semibold">Wallet balance</th>
                <th className="px-6 py-4 font-semibold">Pending balance</th>
                <th className="px-6 py-4 font-semibold">Deposit Fee</th>
                <th className="px-6 py-4 font-semibold">Withdraw Fee</th>
                <th className="px-6 py-4 font-semibold">Active Status</th>
                <th className="px-6 py-4 font-semibold">Red Flag</th>
                <th className="px-6 py-4 font-semibold">API Credentials</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={10} className="text-center py-8">
                    <RefreshCw className="animate-spin text-indigo-600 inline mr-2" size={18} /> Loading merchants...
                  </td>
                </tr>
              ) : merchants.length === 0 ? (
                <tr>
                  <td colSpan={10} className="text-center py-8 text-slate-400">No merchants created yet.</td>
                </tr>
              ) : (
                merchants.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className="px-6 py-4 font-bold text-slate-800">{item.name}</td>
                    <td className="px-6 py-4 font-semibold font-mono text-xs text-indigo-600">{item.merchant_id}</td>
                    <td className="px-6 py-4 text-slate-600">{item.email}</td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center space-x-2">
                        <span className="font-bold text-slate-800">{parseFloat(item.wallet_balance).toFixed(2)} INR</span>
                        <button
                          type="button"
                          onClick={() => handleOpenBalanceModal(item)}
                          title="Add / Deduct Wallet Balance"
                          className="p-1.5 rounded-lg bg-indigo-50 hover:bg-indigo-100 text-indigo-600 border border-indigo-200 transition cursor-pointer"
                        >
                          <Pencil size={13} />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleOpenBalanceLogs(item)}
                          title="View Balance Adjustment Log"
                          className="p-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-600 border border-slate-200 transition cursor-pointer"
                        >
                          <History size={13} />
                        </button>
                      </div>
                    </td>
                    <td className="px-6 py-4 font-semibold text-slate-500">{parseFloat(item.pending_balance).toFixed(2)} INR</td>
                    <td className="px-6 py-4 font-semibold text-slate-600">{parseFloat(item.deposit_fee_percent || 7.5).toFixed(2)}%</td>
                    <td className="px-6 py-4 font-semibold text-slate-600">{parseFloat(item.withdrawal_fee_percent || 7.5).toFixed(2)}%</td>
                    <td className="px-6 py-4">
                      <button onClick={() => handleToggleActive(item)}
                              className={`px-3 py-1.5 text-xs font-bold rounded-lg border transition ${
                                item.is_active ? 'bg-green-50 hover:bg-green-100 text-green-700 border-green-200' : 'bg-red-50 hover:bg-red-100 text-red-700 border-red-200'
                              }`}>
                        {item.is_active ? 'ACTIVE' : 'DEACTIVATED'}
                      </button>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <button
                        type="button"
                        onClick={() => handleToggleRedFlag(item)}
                        title={item.is_red_flagged ? 'Click to remove Red Flag (auto-process withdrawals)' : 'Click to Red Flag (hold withdrawals for manual PROCEED)'}
                        className={`inline-flex items-center space-x-1.5 px-3 py-1.5 text-xs font-bold rounded-lg border transition cursor-pointer ${
                          item.is_red_flagged
                            ? 'bg-red-600 hover:bg-red-700 text-white border-red-600 shadow-sm'
                            : 'bg-slate-50 hover:bg-red-50 text-slate-500 hover:text-red-600 border-slate-200 hover:border-red-200'
                        }`}
                      >
                        <Flag size={12} />
                        <span>{item.is_red_flagged ? 'RED FLAGGED' : 'FLAG'}</span>
                      </button>
                    </td>
                    <td className="px-6 py-4 space-x-2 whitespace-nowrap">
                      <button onClick={() => setSelectedSecret(item)}
                              className="text-xs font-bold text-indigo-600 hover:underline inline-block">
                        Reveal Keys
                      </button>
                      <span className="text-slate-300">|</span>
                      <button onClick={() => handleOpenSecurityModal(item)}
                              className="text-xs font-bold text-red-600 hover:underline inline-block">
                        Security
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Merchant Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-slate-950/40 backdrop-blur-sm" onClick={() => setShowAddModal(false)}></div>
          <div className="bg-white border border-slate-200 rounded-2xl p-8 max-w-xl w-full relative z-10 shadow-2xl flex flex-col justify-between max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-6">
              <h3 className="font-bold text-slate-800 text-lg">Add New Merchant Client</h3>
              <button onClick={() => setShowAddModal(false)} className="text-slate-400 hover:text-slate-600 text-lg">×</button>
            </div>

            <form onSubmit={handleAddMerchant} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Company Name</label>
                  <input type="text" value={name} onChange={e => setName(e.target.value)} required
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. WatchPay Client Inc." />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Email Address</label>
                  <input type="email" value={email} onChange={e => setEmail(e.target.value)} required
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. admin@watchpayclient.com" />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Phone (Optional)</label>
                  <input type="text" value={phone} onChange={e => setPhone(e.target.value)}
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. +91 99999 99999" />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">IP Whitelist (Comma Separated)</label>
                  <input type="text" value={ipWhitelist} onChange={e => setIpWhitelist(e.target.value)}
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. 127.0.0.1, 192.168.1.1" />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Merchant notifyUrl</label>
                  <input type="url" value={notifyUrl} onChange={e => setNotifyUrl(e.target.value)}
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="https://..." />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Merchant redirectUrl</label>
                  <input type="url" value={redirectUrl} onChange={e => setRedirectUrl(e.target.value)}
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="https://..." />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Deposit Fee %</label>
                  <input type="number" step="0.01" min="0" max="100" value={depositFee} onChange={e => setDepositFee(e.target.value)} required
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="7.5" />
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-500 mb-1.5">Withdrawal Fee %</label>
                  <input type="number" step="0.01" min="0" max="100" value={withdrawalFee} onChange={e => setWithdrawalFee(e.target.value)} required
                         className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="7.5" />
                </div>
              </div>

              {/* Login Profile */}
              <div className="border-t border-slate-100 pt-4 space-y-4">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Initialize Portal Login Profile</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-500 mb-1.5">Login Username / ID</label>
                    <input type="text" value={loginUser} onChange={e => setLoginUser(e.target.value)} required
                           className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. merchant_username" />
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-500 mb-1.5">Login Password</label>
                    <input type="text" value={loginPass} onChange={e => setLoginPass(e.target.value)} required
                           className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="WinpeyTempPassword123!" />
                  </div>
                </div>
              </div>

              <div className="flex space-x-3 pt-4">
                <button type="button" onClick={() => setShowAddModal(false)}
                        className="flex-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold py-3 rounded-xl text-xs transition">Cancel</button>
                <button type="submit"
                        className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-xl text-xs transition shadow-lg shadow-indigo-600/10">Create Merchant</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Key Viewer Modal */}
      {selectedSecret && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-slate-950/40 backdrop-blur-sm" onClick={() => setSelectedSecret(null)}></div>
          <div className="bg-slate-900 text-white border border-slate-800 rounded-2xl p-6 max-w-md w-full relative z-10 shadow-2xl space-y-4">
            <h4 className="font-bold text-white text-base">API Credentials for {selectedSecret.name}</h4>
            
            <div className="space-y-3 text-xs leading-relaxed">
              <div className="bg-slate-950 rounded-lg p-3 border border-slate-800">
                <span className="text-[10px] text-slate-500 font-semibold uppercase tracking-wider">X-Api-Key (UUID)</span>
                <p className="font-mono text-sm text-slate-200 select-all font-semibold mt-1">{selectedSecret.api_key}</p>
              </div>

              <div className="bg-slate-950 rounded-lg p-3 border border-slate-800">
                <span className="text-[10px] text-slate-500 font-semibold uppercase tracking-wider">X-Api-Secret (Hex)</span>
                <p className="font-mono text-sm text-amber-400 select-all font-semibold mt-1">{selectedSecret.api_secret}</p>
              </div>
              
              <p className="text-[11px] text-slate-400 leading-normal bg-slate-950/50 p-2.5 border border-slate-800 rounded-lg">
                Copy these keys immediately. The X-Api-Secret is stored securely in the Winpey database.
              </p>
            </div>
            
            <button onClick={() => setSelectedSecret(null)}
                    className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-xl text-xs transition">
              Close Credential Panel
            </button>
          </div>
        </div>
      )}

      {/* Security Actions Modal */}
      {securityMerchant && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-slate-950/40 backdrop-blur-sm" onClick={() => !securityLoading && setSecurityMerchant(null)}></div>
          <div className="bg-white border border-slate-200 rounded-2xl p-8 max-w-lg w-full relative z-10 shadow-2xl space-y-6 max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center pb-4 border-b border-slate-100">
              <div>
                <h3 className="font-bold text-slate-800 text-base flex items-center space-x-2">
                  <Shield size={18} className="text-indigo-600" />
                  <span>Security & Fee Controls: {securityMerchant.name}</span>
                </h3>
                <p className="text-xs text-slate-400 mt-1">Configure transaction fee margins and manage credentials.</p>
              </div>
              <button onClick={() => !securityLoading && setSecurityMerchant(null)} className="text-slate-400 hover:text-slate-600 text-lg">×</button>
            </div>

            {/* Transaction Fee Settings */}
            <div className="space-y-3 pb-6 border-b border-slate-100">
              <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">Transaction Fee Settings</h4>
              <div className="bg-slate-50 border border-slate-150 rounded-xl p-4 space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold text-slate-500 mb-1.5">Deposit Fee %</label>
                    <input type="number" step="0.01" min="0" max="100" value={editDepositFee} onChange={e => setEditDepositFee(e.target.value)} required
                           className="w-full bg-white border border-slate-200 rounded-xl py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-500 mb-1.5">Withdrawal Fee %</label>
                    <input type="number" step="0.01" min="0" max="100" value={editWithdrawalFee} onChange={e => setEditWithdrawalFee(e.target.value)} required
                           className="w-full bg-white border border-slate-200 rounded-xl py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
                  </div>
                </div>
                <div className="flex justify-end">
                  <button type="button" onClick={handleSaveFees} disabled={securityLoading}
                          className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 px-4 rounded-xl text-xs transition shadow-lg shadow-indigo-600/10 disabled:opacity-50">
                    {securityLoading ? 'Saving...' : 'Save Fee Rates'}
                  </button>
                </div>
              </div>
            </div>

            {/* Reset 2FA Section */}
            <div className="space-y-3 pb-6 border-b border-slate-100">
              <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">Two-Factor Authentication (2FA)</h4>
              <div className="bg-red-50 border border-red-100 rounded-xl p-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div className="space-y-1">
                  <p className="text-xs font-bold text-slate-800">Reset Google Authenticator</p>
                  <p className="text-[11px] text-slate-500 leading-relaxed">
                    This will delete their current 2FA secret. On their next login, they will be forced to scan a new QR code to register their authenticator.
                  </p>
                </div>
                <button type="button" onClick={handleReset2FA} disabled={securityLoading}
                        className="bg-red-600 hover:bg-red-700 text-white font-bold py-2.5 px-4 rounded-xl text-xs transition duration-200 shrink-0 shadow-lg shadow-red-600/10 flex items-center space-x-1.5 self-start md:self-center disabled:opacity-50">
                  <span>Reset 2FA</span>
                </button>
              </div>
            </div>

            {/* Reset Password Section */}
            <form onSubmit={handleResetPassword} className="space-y-4">
              <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">Administrative Password Reset</h4>
              
              <div className="space-y-4 bg-slate-50 border border-slate-100 rounded-xl p-4">
                <div className="space-y-1.5">
                  <label className="block text-xs font-semibold text-slate-500">New Password</label>
                  <input type="text" value={securityResetPass} onChange={e => setSecurityResetPass(e.target.value)} required
                         disabled={securityLoading}
                         className="w-full bg-white border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition disabled:opacity-50" 
                         placeholder="Min 8 chars, 1 uppercase, 1 lowercase, 1 number, 1 special char" />
                </div>

                <div className="flex items-center space-x-2">
                  <input type="checkbox" id="force_change" checked={securityForcePassChange} 
                         onChange={e => setSecurityForcePassChange(e.target.checked)} disabled={securityLoading}
                         className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500 transition" />
                  <label htmlFor="force_change" className="text-xs text-slate-600 font-semibold cursor-pointer">
                    Force user to change password on next login
                  </label>
                </div>

                <div className="flex space-x-3 pt-2">
                  <button type="button" onClick={() => setSecurityMerchant(null)} disabled={securityLoading}
                          className="flex-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold py-3 rounded-xl text-xs transition disabled:opacity-50">
                    Close Panel
                  </button>
                  <button type="submit" disabled={securityLoading}
                          className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-xl text-xs transition shadow-lg shadow-indigo-600/10 disabled:opacity-50">
                    {securityLoading ? 'Saving...' : 'Reset Password'}
                  </button>
                </div>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Wallet Balance Adjust Modal (Pencil Icon) */}
      {balanceMerchant && (
        <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-200">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-base font-bold text-slate-800">Adjust Wallet Balance</h3>
                <p className="text-xs text-slate-500 mt-0.5">{balanceMerchant.name} ({balanceMerchant.merchant_id})</p>
              </div>
              <button onClick={() => setBalanceMerchant(null)} className="text-slate-400 hover:text-slate-600 text-lg font-bold">×</button>
            </div>

            <div className="bg-slate-50 border border-slate-200 rounded-xl p-3 mb-4 flex justify-between items-center text-xs">
              <span className="text-slate-500 font-semibold">Current Balance</span>
              <span className="font-bold text-slate-800 font-mono text-sm">{parseFloat(balanceMerchant.wallet_balance).toFixed(2)} INR</span>
            </div>

            <form onSubmit={handleAdjustBalance} className="space-y-4">
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setBalanceAction('CREDIT')}
                  className={`py-2.5 rounded-xl text-xs font-bold border transition cursor-pointer ${
                    balanceAction === 'CREDIT'
                      ? 'bg-emerald-600 text-white border-emerald-600'
                      : 'bg-slate-50 text-slate-600 border-slate-200 hover:bg-slate-100'
                  }`}
                >
                  + Add (Credit)
                </button>
                <button
                  type="button"
                  onClick={() => setBalanceAction('DEBIT')}
                  className={`py-2.5 rounded-xl text-xs font-bold border transition cursor-pointer ${
                    balanceAction === 'DEBIT'
                      ? 'bg-red-600 text-white border-red-600'
                      : 'bg-slate-50 text-slate-600 border-slate-200 hover:bg-slate-100'
                  }`}
                >
                  - Deduct (Debit)
                </button>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Amount (INR)</label>
                <input
                  type="number"
                  step="0.01"
                  min="0.01"
                  required
                  value={balanceAmount}
                  onChange={e => setBalanceAmount(e.target.value)}
                  placeholder="e.g. 5000.00"
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl py-2.5 px-3.5 text-sm font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>

              {balanceAmount && !isNaN(parseFloat(balanceAmount)) && parseFloat(balanceAmount) > 0 && (
                <div className="bg-indigo-50 border border-indigo-100 rounded-xl p-2.5 flex justify-between items-center text-xs">
                  <span className="text-indigo-700 font-semibold">New Balance Preview</span>
                  <span className="font-bold font-mono text-indigo-800">
                    {(
                      parseFloat(balanceMerchant.wallet_balance) +
                      (balanceAction === 'CREDIT' ? parseFloat(balanceAmount) : -parseFloat(balanceAmount))
                    ).toFixed(2)} INR
                  </span>
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Note / Reason (Saved in Log)</label>
                <input
                  type="text"
                  value={balanceNote}
                  onChange={e => setBalanceNote(e.target.value)}
                  placeholder="e.g. Manual settlement top-up / correction"
                  className="w-full bg-slate-50 border border-slate-200 rounded-xl py-2.5 px-3.5 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>

              <div className="flex space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => setBalanceMerchant(null)}
                  disabled={balanceLoading}
                  className="flex-1 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold py-2.5 rounded-xl text-xs transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={balanceLoading}
                  className={`flex-1 text-white font-bold py-2.5 rounded-xl text-xs transition ${
                    balanceAction === 'CREDIT' ? 'bg-emerald-600 hover:bg-emerald-700' : 'bg-red-600 hover:bg-red-700'
                  } disabled:opacity-50`}
                >
                  {balanceLoading ? 'Updating...' : balanceAction === 'CREDIT' ? 'Credit Balance' : 'Debit Balance'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Balance Adjustment Log Modal (History Icon) */}
      {logMerchant && (
        <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-3xl w-full p-6 shadow-2xl border border-slate-200 max-h-[85vh] flex flex-col">
            <div className="flex items-center justify-between mb-4 flex-shrink-0">
              <div>
                <h3 className="text-base font-bold text-slate-800">Wallet Balance Adjustment Log</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  {logMerchant.name} ({logMerchant.merchant_id}) — Current: <strong className="font-mono text-slate-700">{parseFloat(logMerchant.wallet_balance).toFixed(2)} INR</strong>
                </p>
              </div>
              <button onClick={() => setLogMerchant(null)} className="text-slate-400 hover:text-slate-600 text-lg font-bold">×</button>
            </div>

            <div className="overflow-auto flex-grow border border-slate-200 rounded-xl">
              {logsLoading ? (
                <div className="flex items-center justify-center py-12">
                  <RefreshCw className="animate-spin text-indigo-600" size={24} />
                </div>
              ) : balanceLogs.length === 0 ? (
                <div className="text-center py-12 text-xs text-slate-400">No balance adjustments recorded yet.</div>
              ) : (
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-200 sticky top-0">
                    <tr>
                      <th className="px-4 py-3">Date & Time</th>
                      <th className="px-4 py-3">Type</th>
                      <th className="px-4 py-3">Amount</th>
                      <th className="px-4 py-3">Before → After</th>
                      <th className="px-4 py-3">Admin</th>
                      <th className="px-4 py-3">Note</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {balanceLogs.map((l) => (
                      <tr key={l.id} className="hover:bg-slate-50/70">
                        <td className="px-4 py-3 whitespace-nowrap text-slate-500 font-mono text-[11px]">
                          {new Date(l.created_at).toLocaleString()}
                        </td>
                        <td className="px-4 py-3">
                          <span className={`px-2 py-0.5 rounded-md font-bold text-[10px] ${
                            l.action === 'CREDIT' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-red-50 text-red-700 border border-red-200'
                          }`}>
                            {l.action === 'CREDIT' ? '+ CREDIT' : '- DEBIT'}
                          </span>
                        </td>
                        <td className={`px-4 py-3 font-bold font-mono whitespace-nowrap ${l.action === 'CREDIT' ? 'text-emerald-700' : 'text-red-600'}`}>
                          {l.action === 'CREDIT' ? '+' : '-'}{l.amount.toFixed(2)} INR
                        </td>
                        <td className="px-4 py-3 font-mono whitespace-nowrap text-slate-600">
                          {l.balance_before.toFixed(2)} → <strong className="text-slate-800">{l.balance_after.toFixed(2)}</strong>
                        </td>
                        <td className="px-4 py-3 text-slate-600 font-semibold">{l.admin}</td>
                        <td className="px-4 py-3 text-slate-500">{l.note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>

            <div className="flex justify-end pt-4 flex-shrink-0">
              <button
                type="button"
                onClick={() => setLogMerchant(null)}
                className="bg-slate-900 hover:bg-slate-800 text-white font-semibold px-5 py-2.5 rounded-xl text-xs transition"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function AdminDeposits() {
  const [deps, setDeps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [merchants, setMerchants] = useState([]);

  // Advanced Filters State
  const [filterMerchant, setFilterMerchant] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [amountMin, setAmountMin] = useState('');
  const [amountMax, setAmountMax] = useState('');
  const [utrQuery, setUtrQuery] = useState('');
  const [mchOrderQuery, setMchOrderQuery] = useState('');
  const [platOrderQuery, setPlatOrderQuery] = useState('');
  
  // Pagination State
  const [currentPage, setCurrentPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  // Filters Collapsed State
  const [filtersOpen, setFiltersOpen] = useState(false);

  const fetchMerchants = async () => {
    try {
      const data = await api.get('/admin-api/merchants/');
      setMerchants(data.results || data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchAll = async () => {
    setLoading(true);
    try {
      const path = `/admin-api/transactions/deposits/?page=${currentPage}&merchant=${filterMerchant}&status=${filterStatus}&date_from=${dateFrom}&date_to=${dateTo}&amount_min=${amountMin}&amount_max=${amountMax}&utr=${utrQuery}&platform_order_id=${platOrderQuery}&merchant_order_id=${mchOrderQuery}`;
      const data = await api.get(path);
      setDeps(data.results || data);
      setTotalCount(data.count || (data.results ? data.results.length : data.length));
      setTotalPages(Math.ceil((data.count || 1) / 20));
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMerchants();
  }, []);

  useEffect(() => {
    fetchAll();
  }, [currentPage, filterStatus, filterMerchant]);

  const handleApplyFilters = (e) => {
    if (e) e.preventDefault();
    setCurrentPage(1);
    fetchAll();
  };

  const handleResetFilters = () => {
    setDateFrom('');
    setDateTo('');
    setAmountMin('');
    setAmountMax('');
    setUtrQuery('');
    setMchOrderQuery('');
    setPlatOrderQuery('');
    setFilterStatus('');
    setFilterMerchant('');
    setCurrentPage(1);
    setTimeout(() => {
      fetchAll();
    }, 0);
  };

  const renderPaginationNumbers = () => {
    const pages = [];
    for (let i = 1; i <= totalPages; i++) {
      pages.push(
        <button
          key={i}
          onClick={() => setCurrentPage(i)}
          className={`w-8 h-8 rounded-lg text-xs font-semibold border transition ${
            currentPage === i 
              ? 'bg-indigo-650 text-white border-indigo-600 shadow-md shadow-indigo-600/10' 
              : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-650'
          }`}
        >
          {i}
        </button>
      );
    }
    return pages;
  };

  return (
    <div className="space-y-6">
      {/* Quick Status & Merchant Filters Bar */}
      <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
        <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-3 w-full md:w-auto">
          <div className="flex space-x-2 overflow-x-auto pb-1 sm:pb-0">
            {['', 'SUCCESS', 'PENDING', 'FAILED'].map((statusOption) => (
              <button key={statusOption}
                      onClick={() => { setFilterStatus(statusOption); setCurrentPage(1); }}
                      className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition whitespace-nowrap ${
                        filterStatus === statusOption ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-650'
                      }`}>
                {statusOption || 'ALL STATUS'}
              </button>
            ))}
          </div>
          
          <select value={filterMerchant} onChange={e => { setFilterMerchant(e.target.value); setCurrentPage(1); }}
                  className="bg-slate-50 border border-slate-200 rounded-lg py-1.5 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition max-w-xs">
            <option value="">ALL MERCHANTS</option>
            {merchants.map((mch) => (
              <option key={mch.id} value={mch.id}>{mch.name} ({mch.merchant_id})</option>
            ))}
          </select>
        </div>

        <button 
          onClick={() => setFiltersOpen(!filtersOpen)}
          className="w-full md:w-auto px-4 py-2 flex items-center justify-center space-x-2 text-xs font-bold text-slate-600 bg-white hover:bg-slate-50 border border-slate-200 rounded-lg transition"
        >
          <Sliders size={14} className="text-indigo-600" />
          <span>{filtersOpen ? 'Hide Search Filters' : 'Advanced Search Filters'}</span>
        </button>
      </div>

      {/* Advanced Razorpay-Style Filters Card */}
      {filtersOpen && (
        <form onSubmit={handleApplyFilters} className="bg-white border border-slate-200 p-5 rounded-2xl shadow-sm space-y-4">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Search Parameters</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Merchant Client</label>
              <select value={filterMerchant} onChange={e => setFilterMerchant(e.target.value)}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition">
                <option value="">ALL MERCHANTS</option>
                {merchants.map((mch) => (
                  <option key={mch.id} value={mch.id}>{mch.name} ({mch.merchant_id})</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Platform Order ID</label>
              <input type="text" placeholder="e.g. WINPEY_D..." value={platOrderQuery} onChange={e => setPlatOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Merchant Order ID</label>
              <input type="text" placeholder="e.g. Order#104..." value={mchOrderQuery} onChange={e => setMchOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Transaction UTR</label>
              <input type="text" placeholder="e.g. 3044..." value={utrQuery} onChange={e => setUtrQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Status</label>
              <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition">
                <option value="">ALL STATUS</option>
                <option value="SUCCESS">SUCCESS</option>
                <option value="PENDING">PENDING</option>
                <option value="FAILED">FAILED</option>
              </select>
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Min Amount (INR)</label>
              <input type="number" placeholder="Min" value={amountMin} onChange={e => setAmountMin(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Max Amount (INR)</label>
              <input type="number" placeholder="Max" value={amountMax} onChange={e => setAmountMax(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Start Date</label>
              <input type="date" value={dateFrom} onChange={e => setDateFrom(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">End Date</label>
              <input type="date" value={dateTo} onChange={e => setDateTo(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
          </div>
          <div className="flex justify-end space-x-2.5 pt-2">
            <button type="button" onClick={handleResetFilters}
                    className="px-4 py-2 text-xs font-bold text-slate-500 bg-slate-100 hover:bg-slate-200 border border-slate-200 rounded-xl transition">
              Reset Filters
            </button>
            <button type="submit"
                    className="px-4 py-2 text-xs font-bold text-white bg-indigo-650 hover:bg-indigo-700 rounded-xl shadow-md shadow-indigo-600/10 transition">
              Apply Filters
            </button>
          </div>
        </form>
      )}

      {/* Main Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-500">
            <thead className="text-xs text-slate-400 uppercase bg-slate-50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold">Merchant Client</th>
                <th className="px-6 py-4 font-semibold">Platform Order ID</th>
                <th className="px-6 py-4 font-semibold">Merchant Order ID</th>
                <th className="px-6 py-4 font-semibold">Amount</th>
                <th className="px-6 py-4 font-semibold">Received</th>
                <th className="px-6 py-4 font-semibold">Fee</th>
                <th className="px-6 py-4 font-semibold">Net Credit</th>
                <th className="px-6 py-4 font-semibold">Status</th>
                <th className="px-6 py-4 font-semibold">UTR</th>
                <th className="px-6 py-4 font-semibold">Date & Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={10} className="text-center py-8">
                    <RefreshCw className="animate-spin text-indigo-600 inline" size={18} /> Loading...
                  </td>
                </tr>
              ) : deps.length === 0 ? (
                <tr>
                  <td colSpan={10} className="text-center py-8 text-slate-400">No deposits recorded.</td>
                </tr>
              ) : (
                deps.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className="px-6 py-4 font-bold text-slate-800">{item.merchant_name} ({item.merchant_code})</td>
                    <td className="px-6 py-4 font-semibold font-mono text-slate-700">{item.platform_order_id}</td>
                    <td className="px-6 py-4 font-mono text-slate-500">{item.merchant_order_id}</td>
                    <td className="px-6 py-4 text-slate-800">{parseFloat(item.amount).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 text-slate-800 font-semibold">{parseFloat(item.actual_amount).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-medium text-red-500">{parseFloat(item.fee_charged || 0).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-bold text-green-600">{parseFloat(item.net_amount || 0).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-2.5 py-1 text-xs font-semibold rounded-full border ${
                        item.status === 'SUCCESS' ? 'text-green-700 bg-green-50 border-green-200' :
                        item.status === 'PENDING' ? 'text-amber-700 bg-amber-50 border-amber-200' :
                        'text-red-700 bg-red-50 border-red-200'
                      }`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 font-mono text-xs">{item.utr || '-'}</td>
                    <td className="px-6 py-4 text-xs text-slate-500 whitespace-nowrap">
                      {new Date(item.created_at).toLocaleString('en-IN', {
                        day: '2-digit', month: '2-digit', year: 'numeric',
                        hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true
                      })}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Pagination Nav Bar */}
      {!loading && totalPages > 1 && (
        <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col sm:flex-row justify-between items-center space-y-3 sm:space-y-0 text-slate-500">
          <span className="text-xs font-semibold">
            Showing {((currentPage - 1) * 20) + 1} to {Math.min(currentPage * 20, totalCount)} of {totalCount} entries
          </span>
          <div className="flex space-x-1.5 items-center">
            <button
              disabled={currentPage === 1}
              onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-650 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Previous
            </button>
            
            {renderPaginationNumbers()}
            
            <button
              disabled={currentPage === totalPages}
              onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-655 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function AdminWithdrawals() {
  const [wds, setWds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [merchants, setMerchants] = useState([]);

  // Advanced Filters State
  const [filterMerchant, setFilterMerchant] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [amountMin, setAmountMin] = useState('');
  const [amountMax, setAmountMax] = useState('');
  const [utrQuery, setUtrQuery] = useState('');
  const [mchOrderQuery, setMchOrderQuery] = useState('');
  const [platOrderQuery, setPlatOrderQuery] = useState('');
  
  // Pagination State
  const [currentPage, setCurrentPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  // Filters Collapsed State
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [proceedingId, setProceedingId] = useState(null);

  const handleProceedWithdrawal = async (item) => {
    if (!window.confirm(`Proceed withdrawal ${item.platform_order_id} (${parseFloat(item.amount).toFixed(2)} ${item.currency}) to WatchPay?`)) {
      return;
    }
    setProceedingId(item.id);
    try {
      const res = await api.post(`/admin-api/transactions/withdrawals/${item.id}/proceed/`, {});
      notify(res.message || 'Withdrawal proceeded to WatchPay!');
      fetchAll();
    } catch (err) {
      notify(err.message || 'Failed to proceed withdrawal', 'error');
      fetchAll();
    } finally {
      setProceedingId(null);
    }
  };

  const fetchMerchants = async () => {
    try {
      const data = await api.get('/admin-api/merchants/');
      setMerchants(data.results || data);
    } catch (err) {
      console.error(err);
    }
  };

  const fetchAll = async () => {
    setLoading(true);
    try {
      const path = `/admin-api/transactions/withdrawals/?page=${currentPage}&merchant=${filterMerchant}&status=${filterStatus}&date_from=${dateFrom}&date_to=${dateTo}&amount_min=${amountMin}&amount_max=${amountMax}&utr=${utrQuery}&platform_order_id=${platOrderQuery}&merchant_order_id=${mchOrderQuery}`;
      const data = await api.get(path);
      setWds(data.results || data);
      setTotalCount(data.count || (data.results ? data.results.length : data.length));
      setTotalPages(Math.ceil((data.count || 1) / 20));
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMerchants();
  }, []);

  useEffect(() => {
    fetchAll();
  }, [currentPage, filterStatus, filterMerchant]);

  const handleApplyFilters = (e) => {
    if (e) e.preventDefault();
    setCurrentPage(1);
    fetchAll();
  };

  const handleResetFilters = () => {
    setDateFrom('');
    setDateTo('');
    setAmountMin('');
    setAmountMax('');
    setUtrQuery('');
    setMchOrderQuery('');
    setPlatOrderQuery('');
    setFilterStatus('');
    setFilterMerchant('');
    setCurrentPage(1);
    setTimeout(() => {
      fetchAll();
    }, 0);
  };

  const renderPaginationNumbers = () => {
    const pages = [];
    for (let i = 1; i <= totalPages; i++) {
      pages.push(
        <button
          key={i}
          onClick={() => setCurrentPage(i)}
          className={`w-8 h-8 rounded-lg text-xs font-semibold border transition ${
            currentPage === i 
              ? 'bg-indigo-650 text-white border-indigo-600 shadow-md shadow-indigo-600/10' 
              : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-655'
          }`}
        >
          {i}
        </button>
      );
    }
    return pages;
  };

  return (
    <div className="space-y-6">
      {/* Quick Status & Merchant Filters Bar */}
      <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
        <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-3 w-full md:w-auto">
          <div className="flex space-x-2 overflow-x-auto pb-1 sm:pb-0">
            {['', 'SUCCESS', 'PROCESSING', 'FAILED', 'PENDING'].map((statusOption) => (
              <button key={statusOption}
                      onClick={() => { setFilterStatus(statusOption); setCurrentPage(1); }}
                      className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition whitespace-nowrap ${
                        filterStatus === statusOption ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white hover:bg-slate-50 border-slate-200 text-slate-655'
                      }`}>
                {statusOption || 'ALL STATUS'}
              </button>
            ))}
          </div>
          
          <select value={filterMerchant} onChange={e => { setFilterMerchant(e.target.value); setCurrentPage(1); }}
                  className="bg-slate-50 border border-slate-200 rounded-lg py-1.5 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition max-w-xs">
            <option value="">ALL MERCHANTS</option>
            {merchants.map((mch) => (
              <option key={mch.id} value={mch.id}>{mch.name} ({mch.merchant_id})</option>
            ))}
          </select>
        </div>

        <button 
          onClick={() => setFiltersOpen(!filtersOpen)}
          className="w-full md:w-auto px-4 py-2 flex items-center justify-center space-x-2 text-xs font-bold text-slate-650 bg-white hover:bg-slate-50 border border-slate-200 rounded-lg transition"
        >
          <Sliders size={14} className="text-indigo-600" />
          <span>{filtersOpen ? 'Hide Search Filters' : 'Advanced Search Filters'}</span>
        </button>
      </div>

      {/* Advanced Razorpay-Style Filters Card */}
      {filtersOpen && (
        <form onSubmit={handleApplyFilters} className="bg-white border border-slate-200 p-5 rounded-2xl shadow-sm space-y-4">
          <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Search Parameters</h4>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Merchant Client</label>
              <select value={filterMerchant} onChange={e => setFilterMerchant(e.target.value)}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition">
                <option value="">ALL MERCHANTS</option>
                {merchants.map((mch) => (
                  <option key={mch.id} value={mch.id}>{mch.name} ({mch.merchant_id})</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Platform Payout ID</label>
              <input type="text" placeholder="e.g. WINPEY_W..." value={platOrderQuery} onChange={e => setPlatOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Merchant Payout ID</label>
              <input type="text" placeholder="e.g. Pay#401..." value={mchOrderQuery} onChange={e => setMchOrderQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Transaction UTR</label>
              <input type="text" placeholder="e.g. 5774..." value={utrQuery} onChange={e => setUtrQuery(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Status</label>
              <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)}
                      className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition">
                <option value="">ALL STATUS</option>
                <option value="SUCCESS">SUCCESS</option>
                <option value="PROCESSING">PROCESSING</option>
                <option value="FAILED">FAILED</option>
                <option value="PENDING">PENDING</option>
              </select>
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Min Amount (INR)</label>
              <input type="number" placeholder="Min" value={amountMin} onChange={e => setAmountMin(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Max Amount (INR)</label>
              <input type="number" placeholder="Max" value={amountMax} onChange={e => setAmountMax(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">Start Date</label>
              <input type="date" value={dateFrom} onChange={e => setDateFrom(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
            <div>
              <label className="block text-[10px] font-bold text-slate-400 uppercase mb-1">End Date</label>
              <input type="date" value={dateTo} onChange={e => setDateTo(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-lg py-2 px-3 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
          </div>
          <div className="flex justify-end space-x-2.5 pt-2">
            <button type="button" onClick={handleResetFilters}
                    className="px-4 py-2 text-xs font-bold text-slate-500 bg-slate-100 hover:bg-slate-200 border border-slate-200 rounded-xl transition">
              Reset Filters
            </button>
            <button type="submit"
                    className="px-4 py-2 text-xs font-bold text-white bg-indigo-650 hover:bg-indigo-700 rounded-xl shadow-md shadow-indigo-600/10 transition">
              Apply Filters
            </button>
          </div>
        </form>
      )}

      {/* Table */}
      <div className="bg-white border border-slate-200 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-500">
            <thead className="text-xs text-slate-400 uppercase bg-slate-50 border-b border-slate-100">
              <tr>
                <th className="px-6 py-4 font-semibold">Merchant Client</th>
                <th className="px-6 py-4 font-semibold">Platform Order ID</th>
                <th className="px-6 py-4 font-semibold">Payee bank details</th>
                <th className="px-6 py-4 font-semibold">Payout Disbursed</th>
                <th className="px-6 py-4 font-semibold">Surcharge Fee</th>
                <th className="px-6 py-4 font-semibold">Total Wallet Debit</th>
                <th className="px-6 py-4 font-semibold">Status</th>
                <th className="px-6 py-4 font-semibold">UTR</th>
                <th className="px-6 py-4 font-semibold">Date & Time</th>
                <th className="px-6 py-4 font-semibold text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={10} className="text-center py-8">
                    <RefreshCw className="animate-spin text-indigo-600 inline mr-2" size={18} /> Loading...
                  </td>
                </tr>
              ) : wds.length === 0 ? (
                <tr>
                  <td colSpan={10} className="text-center py-8 text-slate-400">No withdrawals recorded.</td>
                </tr>
              ) : (
                wds.map((item, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/50">
                    <td className="px-6 py-4 font-bold text-slate-800">{item.merchant_name} ({item.merchant_code})</td>
                    <td className="px-6 py-4 font-semibold font-mono text-slate-700">{item.platform_order_id}</td>
                    <td className="px-6 py-4 text-xs space-y-1 text-slate-700">
                      <p className="font-semibold text-slate-800">{item.account_name}</p>
                      <p className="font-mono text-[10px] text-slate-500">Acc: {item.account_number} | IFSC: {item.ifsc_code}</p>
                    </td>
                    <td className="px-6 py-4 text-slate-800 font-semibold">{parseFloat(item.amount).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-medium text-red-500">{parseFloat(item.fee_charged || 0).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4 font-bold text-slate-900">{parseFloat(parseFloat(item.amount) + parseFloat(item.fee_charged || 0)).toFixed(2)} {item.currency}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-2.5 py-1 text-xs font-semibold rounded-full border ${
                        item.status === 'SUCCESS' ? 'text-green-700 bg-green-50 border-green-200' :
                        item.status === 'PROCESSING' || item.status === 'PENDING' ? 'text-amber-700 bg-amber-50 border-amber-200' :
                        'text-red-700 bg-red-50 border-red-200'
                      }`}>
                        {item.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 font-mono text-xs">{item.utr || '-'}</td>
                    <td className="px-6 py-4 text-xs text-slate-500 whitespace-nowrap">
                      {new Date(item.created_at).toLocaleString('en-IN', {
                        day: '2-digit', month: '2-digit', year: 'numeric',
                        hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true
                      })}
                    </td>
                    <td className="px-6 py-4 text-right whitespace-nowrap">
                      {item.status === 'PENDING' ? (
                        <button
                          type="button"
                          onClick={() => handleProceedWithdrawal(item)}
                          disabled={proceedingId === item.id}
                          className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg text-xs font-bold bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm transition cursor-pointer disabled:opacity-50"
                        >
                          {proceedingId === item.id ? (
                            <RefreshCw className="animate-spin" size={12} />
                          ) : (
                            <Flag size={12} />
                          )}
                          <span>{proceedingId === item.id ? 'SENDING...' : 'PROCEED'}</span>
                        </button>
                      ) : (
                        <span className="text-[11px] font-semibold text-slate-400">—</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Pagination Nav Bar */}
      {!loading && totalPages > 1 && (
        <div className="bg-white border border-slate-200 p-4 rounded-xl shadow-sm flex flex-col sm:flex-row justify-between items-center space-y-3 sm:space-y-0 text-slate-500">
          <span className="text-xs font-semibold">
            Showing {((currentPage - 1) * 20) + 1} to {Math.min(currentPage * 20, totalCount)} of {totalCount} entries
          </span>
          <div className="flex space-x-1.5 items-center">
            <button
              disabled={currentPage === 1}
              onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-650 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Previous
            </button>
            
            {renderPaginationNumbers()}
            
            <button
              disabled={currentPage === totalPages}
              onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
              className="px-3 py-1.5 rounded-lg text-xs font-semibold border bg-white hover:bg-slate-50 border-slate-200 text-slate-655 disabled:opacity-50 disabled:cursor-not-allowed transition"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function AdminSettings() {
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [testing, setTesting] = useState(false);
  const [diagLogs, setDiagLogs] = useState([]);

  // Fields
  const [platformName, setPlatformName] = useState('');
  const [supportEmail, setSupportEmail] = useState('');
  const [watchpayEnabled, setWatchpayEnabled] = useState(true);
  const [watchpayBaseUrl, setWatchpayBaseUrl] = useState('https://api.wataiglobal.com');
  const [watchpayMchId, setWatchpayMchId] = useState('');
  const [watchpayPayinKey, setWatchpayPayinKey] = useState('');
  const [watchpayPayoutKey, setWatchpayPayoutKey] = useState('');
  const [watchpayPayType, setWatchpayPayType] = useState('101');
  const [watchpayBankCode, setWatchpayBankCode] = useState('IDPT0001');
  const [siteBaseUrl, setSiteBaseUrl] = useState('');
  const [depositExpiryMinutes, setDepositExpiryMinutes] = useState(60);

  useEffect(() => {
    const fetchConfig = async () => {
      try {
        const data = await api.get('/admin-api/platform-config/');
        setConfig(data);
        setPlatformName(data.platform_name || 'Winpey');
        setSupportEmail(data.support_email || 'support@winpey.com');
        setWatchpayEnabled(data.watchpay_enabled !== false);
        setWatchpayBaseUrl(data.watchpay_base_url || 'https://api.wataiglobal.com');
        setWatchpayMchId(data.watchpay_mch_id || '');
        setWatchpayPayinKey(data.watchpay_payin_key || '');
        setWatchpayPayoutKey(data.watchpay_payout_key || '');
        setWatchpayPayType(data.watchpay_pay_type || '101');
        setWatchpayBankCode(data.watchpay_bank_code || 'IDPT0001');
        setSiteBaseUrl(data.site_base_url || '');
        setDepositExpiryMinutes(data.deposit_expiry_minutes || 60);
      } catch (err) {
        notify(err.message, 'error');
      } finally {
        setLoading(false);
      }
    };
    fetchConfig();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const payload = {
        platform_name: platformName,
        support_email: supportEmail,
        watchpay_enabled: watchpayEnabled,
        watchpay_base_url: watchpayBaseUrl.trim().replace(/\/+$/, ''),
        watchpay_mch_id: watchpayMchId.trim(),
        watchpay_payin_key: watchpayPayinKey.trim(),
        watchpay_payout_key: watchpayPayoutKey.trim(),
        watchpay_pay_type: watchpayPayType.trim() || '101',
        watchpay_bank_code: watchpayBankCode.trim() || 'IDPT0001',
        site_base_url: siteBaseUrl.trim().replace(/\/+$/, ''),
        deposit_expiry_minutes: Number(depositExpiryMinutes) || 60,
      };
      const updated = await api.post('/admin-api/platform-config/', payload);
      setConfig(updated);
      notify('WatchPay platform settings saved successfully!');
    } catch (err) {
      notify(err.message || 'Config update failed', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleTestConnection = async () => {
    setTesting(true);
    setDiagLogs([]);
    try {
      const res = await api.post('/admin-api/rspay/test-connection', {});
      setDiagLogs(res.logs || []);
      notify(res.success ? 'WatchPay connection verified!' : 'WatchPay check reported issues.', res.success ? 'success' : 'error');
    } catch (err) {
      notify(err.message || 'Diagnostics failed', 'error');
    } finally {
      setTesting(false);
    }
  };

  if (loading && !config) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="animate-spin text-indigo-600" size={32} />
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="bg-white border border-slate-200 p-6 rounded-2xl shadow-sm">
        <h3 className="font-bold text-slate-800 text-lg mb-1.5">WatchPay Gateway Settings</h3>
        <p className="text-xs text-slate-400 leading-relaxed mb-6">
          Configure WatchPay (Pay-in & Pay-out) credentials, MD5 keys, callback URL override, and order expiry. Zero merchant credentials are hardcoded in code.
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-500 mb-1.5">Platform Brand Name</label>
              <input type="text" value={platformName} onChange={e => setPlatformName(e.target.value)} required
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 mb-1.5">Support Email</label>
              <input type="email" value={supportEmail} onChange={e => setSupportEmail(e.target.value)} required
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
            </div>
          </div>

          <div className="border-t border-slate-100 pt-4 space-y-4">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Upstream Processor (WatchPay) Configuration</h4>
              <label className="inline-flex items-center space-x-2 cursor-pointer">
                <input type="checkbox" checked={watchpayEnabled} onChange={e => setWatchpayEnabled(e.target.checked)}
                       className="w-4 h-4 text-indigo-600 rounded border-slate-300" />
                <span className="text-xs font-semibold text-slate-700">watchpay_enabled</span>
              </label>
            </div>

            <div className="border border-indigo-100 bg-indigo-50/50 rounded-xl p-4 text-xs text-indigo-800 leading-relaxed">
              <span className="font-bold">Sandbox Mode Notice:</span>
              <p className="mt-0.5">Leave WatchPay Merchant ID or Payin Key empty to automatically run in the built-in <strong>WatchPay Sandbox Simulator</strong> for local end-to-end testing. Deposits are strictly auto-verified by WatchPay MD5 webhook/query — manual Approve/Reject is disabled.</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">WatchPay Base URL (watchpay_base_url)</label>
                <input type="text" value={watchpayBaseUrl} onChange={e => setWatchpayBaseUrl(e.target.value)} required
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="https://api.wataiglobal.com" />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">WatchPay Merchant ID (watchpay_mch_id)</label>
                <input type="text" value={watchpayMchId} onChange={e => setWatchpayMchId(e.target.value)}
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. 100888001" />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Payin Secret Key (watchpay_payin_key)</label>
                <input type="text" value={watchpayPayinKey} onChange={e => setWatchpayPayinKey(e.target.value)}
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="MD5 Payin Key from WatchPay" />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Payout Secret Key (watchpay_payout_key)</label>
                <input type="text" value={watchpayPayoutKey} onChange={e => setWatchpayPayoutKey(e.target.value)}
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="MD5 Payout Key (optional fallback to Payin Key)" />
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Pay Type (watchpay_pay_type)</label>
                <input type="text" value={watchpayPayType} onChange={e => setWatchpayPayType(e.target.value)}
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="101" />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Default Payout Bank Code</label>
                <input type="text" value={watchpayBankCode} onChange={e => setWatchpayBankCode(e.target.value)}
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="IDPT0001" />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-500 mb-1.5">Pending Order Expiry (Minutes)</label>
                <input type="number" min="1" max="1440" value={depositExpiryMinutes} onChange={e => setDepositExpiryMinutes(e.target.value)}
                       className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" />
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-500 mb-1.5">Site Base URL Override (site_base_url — HTTPS for notify_url & page_url)</label>
              <input type="text" value={siteBaseUrl} onChange={e => setSiteBaseUrl(e.target.value)}
                     className="w-full bg-slate-50 border border-slate-200 rounded-xl py-3 px-4 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 transition" placeholder="https://yourdomain.com (leave blank for auto)" />
            </div>
          </div>

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <button type="submit" disabled={loading}
                    className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3.5 px-4 rounded-xl text-xs transition shadow-lg shadow-indigo-600/10 flex justify-center items-center space-x-2">
              {loading ? <RefreshCw className="animate-spin" size={16} /> : <span>Save WatchPay Settings</span>}
            </button>
            <button type="button" onClick={handleTestConnection} disabled={testing}
                    className="bg-slate-900 hover:bg-slate-800 text-white font-bold py-3.5 px-5 rounded-xl text-xs transition flex justify-center items-center space-x-2">
              {testing ? <RefreshCw className="animate-spin" size={16} /> : <span>Test WatchPay Connection</span>}
            </button>
          </div>
        </form>

        {diagLogs.length > 0 && (
          <div className="mt-5 bg-slate-950 text-emerald-400 p-4 rounded-xl font-mono text-[11px] space-y-1 max-h-60 overflow-y-auto">
            {diagLogs.map((line, idx) => <div key={idx}>{line}</div>)}
          </div>
        )}
      </div>
    </div>
  );
}


// =====================================================================
// MAIN ROUTING BOOTSTRAP
// =====================================================================
function App() {
  useEffect(() => {
    // Support direct visits like /wp-ctrl-8x4k/login without '#'
    const p = window.location.pathname;
    if (p.startsWith('/wp-ctrl-8x4k') && (!window.location.hash || window.location.hash === '#/')) {
      window.location.replace(`/#${p}`);
    }
  }, []);

  return (
    <LanguageProvider>
      <Router>
        <div className="min-h-screen bg-slate-50">
          <Routes>
            {/* Direct redirect to merchant login (no unnecessary landing page) */}
            <Route path="/" element={<Navigate to="/merchant/login" replace />} />
            
            {/* Merchant portal paths */}
            <Route path="/merchant/login" element={<MerchantLogin />} />
            <Route path="/merchant/*" element={<MerchantLayout />} />

            {/* Private Admin panel paths (old /admin/* is hidden and redirects to merchant login) */}
            <Route path="/wp-ctrl-8x4k/login" element={<AdminLogin />} />
            <Route path="/wp-ctrl-8x4k/*" element={<AdminLayout />} />
            
            {/* Wildcard redirect */}
            <Route path="*" element={<Navigate to="/merchant/login" replace />} />
          </Routes>
          
          {/* Unified premium custom toast */}
          <ToastContainer />
        </div>
      </Router>
    </LanguageProvider>
  );
}

export default App;

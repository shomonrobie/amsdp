import React, { useState } from 'react';
import { useRouter } from 'next/router';
import PublicLayout, { PublicIcon } from '../../components/public/PublicLayout';
import { PublicHead, getPublicLocale } from '../../components/public/PublicPage';
import { publicT } from '../../lib/public/content';

export default function DoctorRegister() {
  const router = useRouter();
  const locale = getPublicLocale(router.query);
  const t = (key) => publicT(locale, key);

  const [step, setStep] = useState(1);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [successData, setSuccessData] = useState(null);

  const [form, setForm] = useState({
    doctor_name: '',
    email: '',
    password: '',
    confirm_password: '',
    mobile: '',
    chamber_name: '',
    chamber_code: '',
    address: '',
    phone: '',
    room_name: locale === 'bn' ? 'চেম্বার ০১' : 'Chamber 1',
    bmdc_number: '',
    qualification: '',
    speciality: '',
    consultation_fee: '',
  });

  const update = (field) => (e) => {
    setForm({ ...form, [field]: e.target.value });
    setError('');
  };

  const validateStep1 = () => {
    if (!form.doctor_name.trim()) {
      setError(locale === 'bn' ? 'ডাক্তারের নাম আবশ্যক।' : 'Doctor name is required.');
      return false;
    }
    const emailRegex = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
    if (!emailRegex.test(form.email.trim())) {
      setError(locale === 'bn' ? 'সঠিক ইমেইল ঠিকানা লিখুন।' : 'Please enter a valid email address.');
      return false;
    }
    if (form.password.length < 8) {
      setError(locale === 'bn' ? 'পাসওয়ার্ড কমপক্ষে ৮ অক্ষরের হতে হবে।' : 'Password must be at least 8 characters.');
      return false;
    }
    if (form.password !== form.confirm_password) {
      setError(locale === 'bn' ? 'পাসওয়ার্ড দুটি মিলছে না।' : 'Passwords do not match.');
      return false;
    }
    const mobileRegex = /^01[3-9]\d{8}$/;
    const cleanPhone = form.mobile.replace(/[\s-]/g, '').replace(/^\+880/, '0');
    if (!mobileRegex.test(cleanPhone)) {
      setError(locale === 'bn' ? 'সঠিক বাংলাদেশি মোবাইল নম্বর লিখুন (যেমন: 01712345678)।' : 'Please enter a valid 11-digit Bangladeshi mobile number.');
      return false;
    }
    return true;
  };

  const validateStep2 = () => {
    if (!form.chamber_name.trim()) {
      setError(locale === 'bn' ? 'চেম্বারের নাম আবশ্যক।' : 'Chamber name is required.');
      return false;
    }
    const codeRegex = /^[A-Za-z0-9][A-Za-z0-9_-]{1,49}$/;
    if (!codeRegex.test(form.chamber_code.trim())) {
      setError(locale === 'bn' ? 'চেম্বার কোড ২–৫০ অক্ষরের ইংরেজি অক্ষর ও সংখ্যা হতে হবে (যেমন: drkamal)।' : 'Chamber code must be 2-50 alphanumeric characters (e.g. drkamal).');
      return false;
    }
    return true;
  };

  const validateStep3 = () => {
    if (form.bmdc_number.trim()) {
      const bmdcRegex = /^[A-Z0-9][A-Z0-9-]*[A-Z0-9]$/i;
      const bmdc = form.bmdc_number.trim();
      if (bmdc.length < 3 || bmdc.length > 30 || !bmdcRegex.test(bmdc) || bmdc.includes('--') || !/\d/.test(bmdc)) {
        setError(locale === 'bn' ? 'সঠিক বিএমডিসি নম্বর লিখুন (যেমন: BMDC-A-12345)।' : 'Please enter a valid BMDC registration number (e.g. BMDC-A-12345).');
        return false;
      }
    }
    return true;
  };

  const nextStep = () => {
    if (step === 1 && validateStep1()) setStep(2);
    else if (step === 2 && validateStep2()) setStep(3);
  };

  const prevStep = () => {
    setError('');
    setStep((prev) => Math.max(1, prev - 1));
  };


  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateStep3()) return;
    setBusy(true);
    setError('');

    let key = '';
    try {
      key = sessionStorage.getItem('doctor_reg_key') || '';
      if (!key) {
        key = 'reg-' + Math.random().toString(36).substring(2, 12) + Date.now().toString(36);
        sessionStorage.setItem('doctor_reg_key', key);
      }
    } catch (err) {
      key = 'reg-' + Date.now().toString(36) + Math.random().toString(36).substring(2, 10);
    }

    const payload = {
      doctor_name: form.doctor_name.trim(),
      email: form.email.trim().toLowerCase(),
      password: form.password,
      mobile: form.mobile.replace(/[\s-]/g, '').replace(/^\+880/, '0'),
      chamber_name: form.chamber_name.trim(),
      chamber_code: form.chamber_code.trim().toLowerCase(),
      address: form.address.trim(),
      phone: form.phone.trim() || undefined,
      room_name: form.room_name.trim() || undefined,
      bmdc_number: form.bmdc_number.trim() || undefined,
      qualification: form.qualification.trim() || undefined,
      speciality: form.speciality.trim() || undefined,
      consultation_fee: form.consultation_fee ? parseFloat(form.consultation_fee) : null,
      locale,
    };

    try {
      const res = await fetch('/api/v1/onboarding/doctor-chamber', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Idempotency-Key': key,
        },
        body: JSON.stringify(payload),
      });

      const body = await res.json().catch(() => ({}));
      if (res.status === 201 || res.status === 200) {
        try { sessionStorage.removeItem('doctor_reg_key'); } catch (err) {}
        setSuccessData(body);
      } else if (res.status === 409) {
        setError(body.detail || (locale === 'bn' ? 'এই ইমেইল অথবা চেম্বার কোড ইতোমধ্যে নিবন্ধিত। অনুগ্রহ করে লগইন করুন।' : 'This email or chamber code is already registered. Please sign in.'));
      } else {
        setError(body.detail || (locale === 'bn' ? 'নিবন্ধনে সমস্যা হয়েছে। অনুগ্রহ করে তথ্য যাচাই করে পুনরায় চেষ্টা করুন।' : 'Registration failed. Please check your information and try again.'));
      }
    } catch (err) {
      setError(locale === 'bn' ? 'নেটওয়ার্ক সংযোগে ত্রুটি। অনুগ্রহ করে পুনরায় চেষ্টা করুন।' : 'Network connection error. Please try again.');
    } finally {
      setBusy(false);
    }
  };

  const autoLogin = async () => {
    if (!successData) return;
    setBusy(true);
    try {
      const res = await fetch('/api/v1/staff/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: form.email.trim().toLowerCase(),
          password: form.password,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        sessionStorage.setItem('amsdp_token', data.token);
        sessionStorage.setItem('amsdp_user', JSON.stringify(data.user));
        sessionStorage.removeItem('amsdp_branch');
        window.location.href = '/dashboard';
        return;
      }
    } catch (err) {}
    window.location.href = '/login';
  };


  return (
    <PublicLayout locale={locale} active="/register/doctor">
      <PublicHead
        locale={locale}
        path="/register/doctor"
        title={locale === 'bn' ? 'ডাক্তার রেজিস্ট্রেশন ও প্রাইভেট চেম্বার চালু — AMSDP' : 'Doctor Registration & Private Chamber Launch — AMSDP'}
        description={locale === 'bn' ? 'আপনার ব্যক্তিগত চেম্বার ডিজিটাল করুন।' : 'Register your independent private chamber on AMSDP.'}
      />

      <section className="pub-hero" style={{ minHeight: '80vh', padding: '3rem 0 5rem' }}>
        <div className="pub-container" style={{ maxWidth: 760, margin: '0 auto' }}>
          
          <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
            <div className="pub-badge-pill" style={{ margin: '0 auto 1rem' }}>
              <PublicIcon name="stethoscope" size={16} />
              <span>{locale === 'bn' ? 'স্বতন্ত্র ডাক্তার ও প্রাইভেট চেম্বার' : 'Independent Doctor & Chamber'}</span>
            </div>
            <h1 className="pub-hero-title" style={{ fontSize: 'clamp(1.8rem, 4vw, 2.5rem)', marginBottom: '0.75rem' }}>
              {locale === 'bn' ? 'প্রাইভেট চেম্বার ডিজিটাল লঞ্চ করুন' : 'Launch Your Private Chamber'}
            </h1>
            <p className="pub-hero-lead" style={{ fontSize: '1rem', color: 'var(--pub-ink-secondary)', maxWidth: 600, margin: '0 auto' }}>
              {locale === 'bn'
                ? 'কয়েক মিনিটের মধ্যে আপনার চেম্বার তৈরি করুন, সিরিয়াল কিউ নিয়ন্ত্রণ করুন এবং নিজস্ব সহকারীর সাথে নিরবচ্ছিন্ন পরামর্শ পরিচালনা করুন।'
                : 'Set up your chamber in minutes, orchestrate patient serials, and coordinate with your assistant seamlessly.'}
            </p>
          </div>

          {successData ? (
            <div className="pub-card" style={{ padding: '2.5rem', background: '#fff', borderRadius: 16, border: '1px solid var(--pub-border-subtle)' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: '1.5rem', color: '#047857' }}>
                <div style={{ width: 44, height: 44, borderRadius: '50%', background: '#ecfdf5', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <PublicIcon name="check" size={24} />
                </div>
                <div>
                  <h2 style={{ margin: 0, fontSize: '1.35rem', color: 'var(--pub-ink-primary)' }}>
                    {locale === 'bn' ? 'অভিনন্দন! আপনার চেম্বার সফলভাবে তৈরি হয়েছে' : 'Congratulations! Your Chamber is Ready'}
                  </h2>
                  <p style={{ margin: '0.25rem 0 0', color: 'var(--pub-ink-secondary)', fontSize: '0.9rem' }}>
                    {locale === 'bn' ? 'আপনার ব্যক্তিগত চেম্বার এখন প্রস্তুত।' : 'Your private practice is successfully provisioned.'}
                  </p>
                </div>
              </div>

              <div style={{ background: 'var(--pub-surface-canvas)', padding: '1.25rem', borderRadius: 12, marginBottom: '1.5rem', border: '1px solid var(--pub-border-subtle)' }}>
                <p><strong>{locale === 'bn' ? 'চেম্বার:' : 'Chamber:'}</strong> {form.chamber_name} ({form.chamber_code})</p>
                <p><strong>{locale === 'bn' ? 'লগইন ইমেইল:' : 'Login Email:'}</strong> {form.email}</p>
                <p><strong>{locale === 'bn' ? 'বুকিং লিংক:' : 'Booking Link:'}</strong> <span style={{ color: 'var(--pub-teal-700)' }}>/book/{form.chamber_code.toLowerCase()}</span></p>
              </div>

              <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                <button type="button" onClick={autoLogin} disabled={busy} className="pub-btn pub-btn-primary pub-btn-spring" style={{ flex: '1 1 200px', cursor: 'pointer' }}>
                  <span>{locale === 'bn' ? 'চেম্বার ড্যাশবোর্ডে প্রবেশ করুন' : 'Go to Chamber Dashboard'}</span>
                  <span className="pub-btn-arrow">→</span>
                </button>
                <a href={`/book/${form.chamber_code.toLowerCase()}?lang=${locale}`} className="pub-btn pub-btn-secondary pub-btn-spring" style={{ flex: '1 1 200px', textAlign: 'center' }}>
                  {locale === 'bn' ? 'পাবলিক বুকিং পেজ দেখুন' : 'View Public Booking Page'}
                </a>
              </div>
            </div>
          ) : (
            <div className="pub-card" style={{ padding: '2rem', background: '#fff', borderRadius: 16, border: '1px solid var(--pub-border-subtle)' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '2rem', borderBottom: '1px solid var(--pub-border-subtle)', paddingBottom: '1rem' }}>
                <span style={{ fontWeight: step === 1 ? 700 : 500, color: step >= 1 ? 'var(--pub-teal-700)' : 'inherit' }}>1. {locale === 'bn' ? 'ডাক্তার' : 'Doctor'}</span>
                <span>→</span>
                <span style={{ fontWeight: step === 2 ? 700 : 500, color: step >= 2 ? 'var(--pub-teal-700)' : 'inherit' }}>2. {locale === 'bn' ? 'চেম্বার' : 'Chamber'}</span>
                <span>→</span>
                <span style={{ fontWeight: step === 3 ? 700 : 500, color: step >= 3 ? 'var(--pub-teal-700)' : 'inherit' }}>3. {locale === 'bn' ? 'প্র্যাকটিস' : 'Practice'}</span>
              </div>

              {error && (
                <div style={{ padding: '0.75rem 1rem', background: '#fef2f2', border: '1px solid #fecaca', borderRadius: 8, color: '#991b1b', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
                  {error}
                </div>
              )}

              <form onSubmit={handleSubmit} noValidate>
                {step === 1 && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'পূর্ণ নাম *' : 'Full Name *'}</label>
                      <input type="text" value={form.doctor_name} onChange={update('doctor_name')} placeholder={locale === 'bn' ? 'যেমন: ডা. তারিকুল ইসলাম' : 'e.g. Dr. Tariqul Islam'} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                    </div>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'ইমেইল (লগইন আইডি) *' : 'Email (Login ID) *'}</label>
                      <input type="email" value={form.email} onChange={update('email')} placeholder="" style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                    </div>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'মোবাইল নম্বর (১১ ডিজিট) *' : 'Mobile Number (11 digits) *'}</label>
                      <input type="tel" value={form.mobile} onChange={update('mobile')} placeholder="01712345678" style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                      <div>
                        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'পাসওয়ার্ড (৮+ অক্ষর) *' : 'Password (8+ chars) *'}</label>
                        <input type="password" value={form.password} onChange={update('password')} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                      </div>
                      <div>
                        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'নিশ্চিত করুন *' : 'Confirm *'}</label>
                        <input type="password" value={form.confirm_password} onChange={update('confirm_password')} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                      </div>
                    </div>
                    <div style={{ marginTop: '0.5rem', display: 'flex', justifyContent: 'flex-end' }}>
                      <button type="button" onClick={nextStep} aria-label={locale === 'bn' ? 'পরবর্তী ধাপ' : 'Next Step'} className="pub-btn pub-btn-primary pub-btn-spring" style={{ cursor: 'pointer' }}>
                        <span>{locale === 'bn' ? 'পরবর্তী: চেম্বার তথ্য' : 'Next: Chamber Info'}</span>
                        <span className="pub-btn-arrow">→</span>
                      </button>
                    </div>
                  </div>
                )}

                {step === 2 && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'ব্যক্তিগত চেম্বারের নাম *' : 'Private Chamber Name *'}</label>
                      <input type="text" value={form.chamber_name} onChange={update('chamber_name')} placeholder={locale === 'bn' ? 'যেমন: তারিকুল স্পেশালাইজড চেম্বার' : 'e.g. Tariqul Specialized Chamber'} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                    </div>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'চেম্বার কোড (বুকিং লিংক ইউআরএল) *' : 'Chamber Code (Booking URL Handle) *'}</label>
                      <div style={{ display: 'flex', alignItems: 'center' }}>
                        <span style={{ padding: '0.65rem 0.8rem', background: 'var(--pub-surface-subtle)', border: '1px solid var(--pub-border-subtle)', borderRight: 'none', borderRadius: '6px 0 0 6px', color: 'var(--pub-ink-muted)', fontSize: '0.9rem' }}>/book/</span>
                        <input type="text" value={form.chamber_code} onChange={update('chamber_code')} placeholder="" style={{ flex: 1, padding: '0.65rem', borderRadius: '0 6px 6px 0', border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} required />
                      </div>
                    </div>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'চেম্বারের ঠিকানা' : 'Chamber Address'}</label>
                      <input type="text" value={form.address} onChange={update('address')} placeholder={locale === 'bn' ? 'যেমন: বাড়ি ১২, রোড ৫, ধানমন্ডি, ঢাকা' : 'e.g. House 12, Road 5, Dhanmondi, Dhaka'} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                      <div>
                        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'চেম্বার হটলাইন ফোন' : 'Hotline Phone'}</label>
                        <input type="tel" value={form.phone} onChange={update('phone')} placeholder="01800000000" style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                      </div>
                      <div>
                        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'কনসালটেশন রুমের নাম' : 'Room Name'}</label>
                        <input type="text" value={form.room_name} onChange={update('room_name')} placeholder={locale === 'bn' ? 'চেম্বার ০১' : 'Chamber 1'} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                      </div>
                    </div>
                    <div style={{ marginTop: '0.5rem', display: 'flex', justifyContent: 'space-between' }}>
                      <button type="button" onClick={prevStep} aria-label={locale === 'bn' ? 'পূর্ববর্তী ধাপ' : 'Previous Step'} className="pub-btn pub-btn-secondary" style={{ cursor: 'pointer' }}>← {locale === 'bn' ? 'পূর্ববর্তী' : 'Back'}</button>
                      <button type="button" onClick={nextStep} aria-label={locale === 'bn' ? 'পরবর্তী ধাপ' : 'Next Step'} className="pub-btn pub-btn-primary pub-btn-spring" style={{ cursor: 'pointer' }}>
                        <span>{locale === 'bn' ? 'পরবর্তী: প্র্যাকটিস ও ফি' : 'Next: Practice & Fees'}</span>
                        <span className="pub-btn-arrow">→</span>
                      </button>
                    </div>
                  </div>
                )}

                {step === 3 && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'বিএমডিসি নম্বর (BMDC Number)' : 'BMDC Registration Number'}</label>
                      <input type="text" value={form.bmdc_number} onChange={update('bmdc_number')} placeholder="" style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                      <small style={{ color: 'var(--pub-ink-muted)', display: 'block', marginTop: '0.2rem' }}>{locale === 'bn' ? 'যেমন: BMDC-A-12345। যাচাই সম্পন্ন না হওয়া পর্যন্ত এটি আনভেরিফায়েড থাকবে।' : 'e.g. BMDC-A-12345. Accurately recorded as unverified until proofed.'}</small>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                      <div>
                        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'স্পেশালিটি' : 'Speciality'}</label>
                        <input type="text" value={form.speciality} onChange={update('speciality')} placeholder={locale === 'bn' ? 'মেডিসিন' : 'General Medicine'} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                      </div>
                      <div>
                        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'পরামর্শ ফি (টাকা)' : 'Consultation Fee (BDT)'}</label>
                        <input type="number" value={form.consultation_fee} onChange={update('consultation_fee')} placeholder="800" style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                      </div>
                    </div>
                    <div>
                      <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{locale === 'bn' ? 'শিক্ষাগত ডিগ্রি ও উপাধি' : 'Qualifications'}</label>
                      <input type="text" value={form.qualification} onChange={update('qualification')} placeholder={locale === 'bn' ? 'এমবিবিএস (ডিএমসি), এফসিপিএস (মেডিসিন)' : 'MBBS (DMC), FCPS (Medicine)'} style={{ width: '100%', padding: '0.65rem', borderRadius: 6, border: '1px solid var(--pub-border-subtle)', fontSize: '1rem', boxSizing: 'border-box' }} />
                    </div>
                    <div style={{ marginTop: '0.5rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <button type="button" onClick={prevStep} disabled={busy} className="pub-btn pub-btn-secondary" style={{ cursor: 'pointer' }}>← {locale === 'bn' ? 'পূর্ববর্তী' : 'Back'}</button>
                      <button type="submit" disabled={busy} className="pub-btn pub-btn-primary pub-btn-spring" style={{ cursor: busy ? 'not-allowed' : 'pointer' }}>
                        <span>{busy ? (locale === 'bn' ? 'চেম্বার তৈরি হচ্ছে...' : 'Provisioning...') : (locale === 'bn' ? 'চেম্বার চালু করুন' : 'Launch Chamber')}</span> →
                      </button>
                    </div>
                  </div>
                )}
              </form>
            </div>
          )}

        </div>
      </section>
    </PublicLayout>
  );
}

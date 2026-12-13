/* Public website configuration.
 *
 * Keep commercial and deployment-sensitive values here, not in page markup.
 * Pricing is provisional and must remain disabled until the owner approves it.
 */
export const SITE = {
  name: 'AMSDP',
  fullName: 'Appointment Management System for Doctors and Patients',
  locale: 'bn',
  locales: ['bn', 'en'],
  canonicalOrigin: process.env.NEXT_PUBLIC_AMSDP_SITE_ORIGIN || '',
  contactEndpoint: process.env.NEXT_PUBLIC_AMSDP_CONTACT_ENDPOINT || '',
  demoBackendReady: false,
  pricingApproved: false,
};

export const PRICING = {
  currency: 'BDT',
  locale: 'bn-BD',
  approved: false,
  singleBranchMonthly: 2490,
  tiers: [
    { minBranches: 2, maxBranches: 3, perBranchMonthly: 2290 },
    { minBranches: 4, maxBranches: 7, perBranchMonthly: 1990 },
    { minBranches: 8, maxBranches: 15, perBranchMonthly: 1790 },
    { minBranches: 16, maxBranches: null, perBranchMonthly: null },
  ],
  configurable: {
    doctorLimits: 'To be confirmed by the product owner.',
    staffLimits: 'To be confirmed by the product owner.',
    onboarding: 'To be confirmed by the product owner.',
    sms: 'Provider and charges depend on the selected operator.',
    migration: 'To be confirmed by the product owner.',
    addOns: 'To be confirmed by the product owner.',
  },
};

export const PUBLIC_ROUTES = [
  { href: '/public', key: 'pubHome' },
  { href: '/public/features', key: 'pubFeatures' },
  { href: '/public/solutions', key: 'pubSolutions' },
  { href: '/public/pricing', key: 'pubPricing' },
  { href: '/public/about', key: 'pubAbout' },
  { href: '/public/contact', key: 'pubContact' },
  { href: '/public/demo', key: 'pubDemo' },
  { href: '/public/faq', key: 'pubFaq' },
  { href: '/public/privacy', key: 'pubPrivacy' },
  { href: '/public/terms', key: 'pubTerms' },
];

export const CAPABILITIES = [
  {
    icon: 'calendar',
    key: 'pubCapAppointments',
    detail: 'pubCapAppointmentsDetail',
  },
  {
    icon: 'users',
    key: 'pubCapPatients',
    detail: 'pubCapPatientsDetail',
  },
  {
    icon: 'stethoscope',
    key: 'pubCapDoctors',
    detail: 'pubCapDoctorsDetail',
  },
  {
    icon: 'layers',
    key: 'pubCapBranches',
    detail: 'pubCapBranchesDetail',
  },
  {
    icon: 'list',
    key: 'pubCapQueue',
    detail: 'pubCapQueueDetail',
  },
  {
    icon: 'shield',
    key: 'pubCapAccess',
    detail: 'pubCapAccessDetail',
  },
];

export const SEGMENTS = [
  {
    icon: 'user',
    title: 'pubSegChamber',
    body: 'pubSegChamberBody',
    points: ['pubSegChamberP1', 'pubSegChamberP2', 'pubSegChamberP3'],
  },
  {
    icon: 'building',
    title: 'pubSegClinic',
    body: 'pubSegClinicBody',
    points: ['pubSegClinicP1', 'pubSegClinicP2', 'pubSegClinicP3'],
  },
  {
    icon: 'network',
    title: 'pubSegMulti',
    body: 'pubSegMultiBody',
    points: ['pubSegMultiP1', 'pubSegMultiP2', 'pubSegMultiP3'],
  },
];

export const FAQS = [
  ['pubFaq1Q', 'pubFaq1A'],
  ['pubFaq2Q', 'pubFaq2A'],
  ['pubFaq3Q', 'pubFaq3A'],
  ['pubFaq4Q', 'pubFaq4A'],
  ['pubFaq5Q', 'pubFaq5A'],
  ['pubFaq6Q', 'pubFaq6A'],
  ['pubFaq7Q', 'pubFaq7A'],
  ['pubFaq8Q', 'pubFaq8A'],
];

export function priceForBranches(count) {
  const n = Math.max(1, Number(count) || 1);
  if (n === 1) return { perBranch: PRICING.singleBranchMonthly, total: PRICING.singleBranchMonthly, custom: false };
  const tier = PRICING.tiers.find((t) => n >= t.minBranches && (t.maxBranches === null || n <= t.maxBranches));
  if (!tier || tier.perBranchMonthly === null) return { perBranch: null, total: null, custom: true };
  return { perBranch: tier.perBranchMonthly, total: tier.perBranchMonthly * n, custom: false };
}
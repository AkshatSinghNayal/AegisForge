// Deployment secrets remain server-side request-time values, never VITE_ values.
const validOrigin = (value, suffix) => {
  try {
    const url = new URL(value);
    return (
      url.protocol === 'https:' &&
      url.origin === value &&
      !url.username &&
      !url.password &&
      url.hostname.endsWith(suffix)
    );
  } catch {
    return false;
  }
};
if (
  !validOrigin(process.env.AEGIS_API_ORIGIN, '.onrender.com') ||
  !validOrigin(process.env.VITE_SITE_URL, '.vercel.app') ||
  Boolean(process.env.VITE_API_BASE_URL) ||
  (process.env.AEGIS_EDGE_SECRET ?? '').length < 32
) {
  console.error(
    'Deployment edge origin or credential missing/invalid; values withheld.',
  );
  process.exit(1);
}
if (
  Object.keys(process.env).some((key) =>
    /^VITE_.*(?:SECRET|TOKEN|PASSWORD|PRIVATE|ACCESS_KEY)/i.test(key),
  )
) {
  console.error(
    'Secret-shaped public build variable rejected; values withheld.',
  );
  process.exit(1);
}

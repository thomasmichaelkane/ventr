// Helper function to generate realistic logo placeholder
export function generateLogoUrl(companyName: string, seed: number): string {
  const colors = ['3b82f6', '10b981', 'f59e0b', 'ef4444', '8b5cf6', 'f97316', '06b6d4', 'ec4899'];
  const backgroundColor = colors[seed % colors.length];
  
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(companyName)}&size=128&background=${backgroundColor}&color=fff&bold=true&format=png`;
}
export function getAutoGrade(birthYear: number): string {
  const age = new Date().getFullYear() - birthYear
  if (age <= 2) return '영아'
  if (age <= 6) return '유아'
  if (age <= 12) return `초등${age - 6}`
  if (age <= 15) return `중${age - 12}`
  if (age <= 18) return `고${age - 15}`
  return 'N수생/대학생'
}

export function getChildAge(birthYear: number): number {
  return new Date().getFullYear() - birthYear
}

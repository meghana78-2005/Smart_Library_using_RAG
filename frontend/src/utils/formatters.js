/**
 * UI display formatters for branches, syllabus provenance, and verification status.
 * Pure presentation helpers — backend filtering values and database data remain unchanged.
 */

const CANONICAL_BRANCH_LABELS = {
  CSE: 'CSE',
  'CSE-AIDS': 'CSE (AI&DS)',
  'CSE-AIML': 'CSE (AI&ML)',
  ECE: 'ECE',
  EEE: 'EEE',
  CIVIL: 'Civil Engineering',
  MECH: 'Mechanical Engineering',
};

// Known alias / duplicate-case tokens mapped to their canonical branch code
const BRANCH_ALIAS_TO_CANONICAL = {
  AIDS: 'CSE-AIDS',
  'AI&DS': 'CSE-AIDS',
  AIML: 'CSE-AIML',
  'AI&ML': 'CSE-AIML',
  CSM: 'CSE-AIML',
  CIVIL: 'CIVIL',
  'CIVIL ENGINEERING': 'CIVIL',
  MECH: 'MECH',
  MECHANICAL: 'MECH',
  'MECHANICAL ENGINEERING': 'MECH',
};

/**
 * Deduplicates raw /api/metadata/filters branch tokens into clean dropdown options.
 * Preserves exact canonical codes expected by the backend filter endpoints.
 */
export function getCleanBranchOptions(rawBranches = []) {
  const seen = new Set();
  const options = [];

  for (const token of rawBranches) {
    const raw = (token || '').trim();
    if (!raw) continue;
    const upper = raw.toUpperCase();
    const canonical = BRANCH_ALIAS_TO_CANONICAL[upper] || upper;
    if (seen.has(canonical)) continue;
    seen.add(canonical);
    options.push({
      value: canonical,
      label: CANONICAL_BRANCH_LABELS[canonical] || raw,
    });
  }

  return options.sort((a, b) => a.label.localeCompare(b.label));
}

/**
 * Maps a curriculum_recommendations.source_status value to an accurate label.
 * Never labels secondary, affiliated, autonomous, or Scribd copies as "Official".
 */
export function getSourceStatusMeta(sourceStatus) {
  switch (sourceStatus) {
    case 'official_jntuk_r23':
      return {
        label: 'Official JNTUK R23 Syllabus',
        shortLabel: 'Official JNTUK R23',
        tone: 'official',
      };
    case 'jntuk_r23_affiliated_copy':
      return {
        label: 'Affiliated College Syllabus Copy (R23)',
        shortLabel: 'Affiliated Copy',
        tone: 'affiliated',
      };
    case 'autonomous_ucek_eee_r23':
      return {
        label: 'Autonomous Syllabus Copy (UCEK EEE)',
        shortLabel: 'Autonomous (UCEK EEE)',
        tone: 'autonomous',
      };
    case 'autonomous_sietk_csm_r23':
      return {
        label: 'Autonomous Syllabus Copy (SIETK CSM)',
        shortLabel: 'Autonomous (SIETK CSM)',
        tone: 'autonomous',
      };
    case 'jntuk_branded_secondary_hosted_copy':
    case 'jntuk_r23_syllabus_copy_secondary_host':
      return {
        label: 'Secondary-Hosted Syllabus Copy',
        shortLabel: 'Secondary-Hosted Copy',
        tone: 'secondary',
      };
    case 'jntuk_r23_scribd_copy':
      return {
        label: 'Scribd Syllabus Copy (Unverified Host)',
        shortLabel: 'Scribd Copy',
        tone: 'scribd',
      };
    default:
      return {
        label: sourceStatus
          ? `Syllabus Copy (${String(sourceStatus).replaceAll('_', ' ')})`
          : 'Syllabus Copy (Source Unspecified)',
        shortLabel: 'Syllabus Copy',
        tone: 'secondary',
      };
  }
}

/**
 * Maps books.catalog_verification_status to a readable badge label and tone.
 */
export function getVerificationStatusMeta(status) {
  if (status === 'publisher_catalog_verified') {
    return {
      label: 'Publisher Catalog Verified',
      tone: 'verified',
    };
  }
  if (status === 'external_catalog_verified') {
    return {
      label: 'External Catalog Verified',
      tone: 'unverified',
    };
  }
  if (status === 'syllabus_citation_not_individually_catalog_verified') {
    return {
      label: 'Syllabus Citation (Not Individually Verified)',
      tone: 'unverified',
    };
  }
  if (!status || status === 'Not verified') {
    return {
      label: 'Not verified',
      tone: 'unverified',
    };
  }
  return {
    label: String(status).replaceAll('_', ' '),
    tone: 'unverified',
  };
}

/**
 * Returns book.description if genuinely populated, else a clear fallback without inventing text.
 */
export function getDisplayDescription(description) {
  const cleaned = typeof description === 'string' ? description.trim() : '';
  if (!cleaned || cleaned.toLowerCase() === 'not available') {
    return { text: 'Description not available', isMissing: true };
  }
  return { text: cleaned, isMissing: false };
}

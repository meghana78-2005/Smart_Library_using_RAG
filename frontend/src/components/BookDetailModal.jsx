import React, { useEffect } from 'react';
import { X, ExternalLink, MapPin, AlertTriangle, Info, FileText, ShieldCheck } from 'lucide-react';
import { getVerificationStatusMeta, getDisplayDescription } from '../utils/formatters';

export default function BookDetailModal({ book, onClose }) {
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  if (!book) return null;

  const verificationMeta = getVerificationStatusMeta(book.catalog_verification_status);
  const descriptionInfo = getDisplayDescription(book.description);

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-area">
            <span className="badge badge-system">{book.system_book_id}</span>
            <h2 className="modal-title">{book.title}</h2>
            <p className="modal-author">by {book.author || 'Not available'}</p>
          </div>
          <button className="modal-close-btn" onClick={onClose} aria-label="Close modal">
            <X size={20} />
          </button>
        </div>

        <div className="modal-body">
          {/* Section 1: Bibliographic Catalog Metadata */}
          <section className="modal-section">
            <h3 className="section-title"><Info size={16} /> Catalog Metadata</h3>
            <div className="metadata-grid">
              <div className="meta-item">
                <span className="meta-label">Publisher</span>
                <span className="meta-val">{book.publisher || 'Not available'}</span>
              </div>
              <div className="meta-item">
                <span className="meta-label">Edition</span>
                <span className="meta-val">{book.catalog_edition || book.edition || 'Not available'}</span>
              </div>
              <div className="meta-item">
                <span className="meta-label">Publication Year</span>
                <span className="meta-val">{book.catalog_year || book.publication_year || 'Not available'}</span>
              </div>
              <div className="meta-item">
                <span className="meta-label">ISBN</span>
                <span className="meta-val">{book.isbn || 'Not available'}</span>
              </div>
              <div className="meta-item full-width">
                <span className="meta-label">Catalog Verification</span>
                <div className="verification-meta-row">
                  <span className={`verification-badge verification-${verificationMeta.tone}`}>
                    <ShieldCheck size={14} />
                    <span>{verificationMeta.label}</span>
                  </span>
                  {book.verification_url && (
                    <a
                      href={book.verification_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="source-link"
                    >
                      <span>View Verification Source</span>
                      <ExternalLink size={13} />
                    </a>
                  )}
                </div>
              </div>
              <div className="meta-item full-width">
                <span className="meta-label">Description</span>
                <span className={`meta-val ${descriptionInfo.isMissing ? 'muted' : ''}`}>
                  {descriptionInfo.text}
                </span>
              </div>
            </div>
          </section>

          {/* Section 2: Simulated Shelf Locations */}
          <section className="modal-section">
            <h3 className="section-title"><MapPin size={16} /> Library Shelf Locations</h3>
            <div className="warning-callout">
              <AlertTriangle size={18} className="callout-icon" />
              <div>
                <strong>Simulated Location Warning:</strong> Rack and shelf labels are synthetic/simulated demonstration labels, not confirmed physical college library shelf numbers.
              </div>
            </div>

            <div className="locations-list">
              {book.simulated_locations && book.simulated_locations.length > 0 ? (
                book.simulated_locations.map((loc, idx) => (
                  <div key={idx} className="location-chip">
                    <MapPin size={15} />
                    <span>Rack: <strong>{loc.rack_no}</strong> | Shelf: <strong>{loc.shelf_no}</strong></span>
                    <span className="sim-badge">Simulated</span>
                  </div>
                ))
              ) : (
                <p className="text-muted">No simulated location record found.</p>
              )}
            </div>
          </section>

          {/* Section 3: Physical Holdings & Advisory Disclaimer */}
          <div className="disclaimer-footer-card">
            <FileText size={16} />
            <div>
              <p><strong>Curriculum & Inventory Limitations Notice:</strong></p>
              <p className="disclaimer-text">
                This record reflects JNTUK R23 curriculum syllabus recommendations only. Inclusion in the syllabus does not confirm that this title is currently held or physically present in any individual college library. Physical copy quantities and real-time borrowing availability are not tracked in this dataset.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

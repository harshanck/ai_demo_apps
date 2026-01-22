import { useEffect } from 'react';

const ProductDetails = ({ product, onClose }) => {
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleEscape);
    return () => window.removeEventListener('keydown', handleEscape);
  }, [onClose]);

  if (!product) return null;

  return (
    <div className="product-details-overlay" onClick={onClose}>
      <div className="product-details" onClick={e => e.stopPropagation()}>
        <button className="close-button" onClick={onClose}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
        <div className="product-details-content">
          <div className="product-details-image">
            <img 
              src={product.img || 'https://via.placeholder.com/600x600?text=No+Image'} 
              alt={product.name}
              onError={(e) => {
                e.target.onerror = null;
                e.target.src = 'https://via.placeholder.com/600x600?text=No+Image';
              }}
            />
          </div>
          <div className="product-details-info">
            <h2>{product.name}</h2>
            {product.brand && <div className="product-brand">Brand: {product.brand}</div>}
            
            <div className="product-price">
              Rs {product.price.toLocaleString('en-IN')}
            </div>

            {product.avg_rating > 0 && (
              <div className="product-rating">
                <div className="stars">
                  {[...Array(5)].map((_, i) => (
                    <span 
                      key={i} 
                      className={i < Math.round(product.avg_rating) ? 'star filled' : 'star'}
                    >
                      ★
                    </span>
                  ))}
                </div>
                <span className="rating-count">({product.ratingCount || 0} reviews)</span>
              </div>
            )}

            {product.color && (
              <div className="detail-section">
                <h4>Color</h4>
                <div className="color-options">
                  <div className="color-option selected">
                    <div className="color-swatch" style={{backgroundColor: product.color}}></div>
                    <span>{product.color}</span>
                  </div>
                </div>
              </div>
            )}

            {product.description && (
              <div className="detail-section description-section">
                <h4>Description</h4>
                <div className="description-content">
                  {product.description.replace(/<[^>]*>?/gm, '')}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductDetails;

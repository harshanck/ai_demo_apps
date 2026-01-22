import React, { useState } from 'react';
import ProductDetails from './ProductDetails';

const SearchResults = ({ results, isSearching }) => {
  const [selectedProduct, setSelectedProduct] = useState(null);
  if (isSearching) {
    return (
      <div className="searching-state">
        <div className="loading-spinner"></div>
        <p>Searching for the best matches...</p>
      </div>
    );
  }

  if (!results || results.length === 0) {
    return (
      <div className="empty-state">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
          <circle cx="11" cy="11" r="8"></circle>
          <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          <line x1="8" y1="11" x2="14" y2="11"></line>
        </svg>
        <p>No products found. Try a different search term.</p>
      </div>
    );
  }

  const handleProductClick = (product) => {
    setSelectedProduct(product);
  };

  const handleCloseDetails = () => {
    setSelectedProduct(null);
  };

  return (
    <>
      <div className="product-grid">
      {results.map((product) => (
        <div 
        key={product.p_id} 
        className="product-card"
        onClick={() => handleProductClick(product)}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === 'Enter' && handleProductClick(product)}
      >
          <div className="product-image-container">
            <img 
              src={product.img || 'https://via.placeholder.com/300x300?text=No+Image'} 
              alt={product.name}
              className="product-image"
              onError={(e) => {
                e.target.onerror = null;
                e.target.src = 'https://via.placeholder.com/300x300?text=No+Image';
              }}
            />
          </div>
          <div className="product-content">
            <div className="product-header">
              <h3 className="product-title">{product.name}</h3>
            <div className="product-price">
              Rs {product.price.toLocaleString('en-IN')}
            </div>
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
                <span className="rating-count">({product.ratingCount || 0})</span>
              </div>
            )}
            
            <div className="product-meta">
              {product.brand && (
                <div className="meta-item">
                  <span className="meta-label">Brand:</span>
                  <span className="meta-value">{product.brand}</span>
                </div>
              )}
              {product.color && (
                <div className="meta-item">
                  <span className="meta-label">Color:</span>
                  <div className="color-swatch" style={{backgroundColor: product.color}}></div>
                </div>
              )}
            </div>
            
            {product.description && (
              <p className="product-description">
                {product.description.replace(/<[^>]*>?/gm, '').substring(0, 100)}...
              </p>
            )}
          </div>
        </div>
      ))}
      </div>
      
      {selectedProduct && (
        <ProductDetails 
          product={selectedProduct} 
          onClose={handleCloseDetails} 
        />
      )}
    </>
  );
};

export default SearchResults;

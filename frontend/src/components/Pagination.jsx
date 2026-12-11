import React from 'react';

const Pagination = ({ currentPage, totalPages, onPageChange }) => {
    // Generate page numbers to display
    const getPageNumbers = () => {
        const pages = [];
        const delta = 2; // Number of pages to show before and after current page

        // Always show first page
        // pages.push(1); // We'll handle this logically to avoid duplicates

        const left = currentPage - delta;
        const right = currentPage + delta + 1;

        for (let i = 1; i <= totalPages; i++) {
            if (i === 1 || i === totalPages || (i >= left && i < right)) {
                pages.push(i);
            }
        }

        // Add ellipses
        const pagesWithEllipsis = [];
        let lastPage = null;

        for (const p of pages) {
            if (lastPage) {
                if (p - lastPage === 2) {
                    pagesWithEllipsis.push(lastPage + 1);
                } else if (p - lastPage !== 1) {
                    pagesWithEllipsis.push('...');
                }
            }
            pagesWithEllipsis.push(p);
            lastPage = p;
        }

        return pagesWithEllipsis;
    };

    const pageNumbers = getPageNumbers();

    const btnBaseStyle = {
        padding: '0.5rem 0.75rem',
        border: '1px solid #3b82f6', // Blue border based on image
        background: 'linear-gradient(to bottom, #3b82f6, #2563eb)', // Blue gradient
        color: 'white',
        cursor: 'pointer',
        fontSize: '0.875rem',
        minWidth: '2rem',
        textAlign: 'center',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: 'sans-serif',
        textDecoration: 'none',
        userSelect: 'none',
    };

    const activeBtnStyle = {
        background: 'linear-gradient(to bottom, #60a5fa, #3b82f6)', // Lighter blue for active/hover
        // fontWeight: 'bold' // Maybe not needed if color distinguishes enough
    };

    const disabledBtnStyle = {
        opacity: 0.5,
        cursor: 'not-allowed',
        background: '#9ca3af', // Grey for disabled
        border: '1px solid #9ca3af'
    };

    // Helper for styles
    const getStyle = (isCheck, isDisabled) => {
        let style = { ...btnBaseStyle };
        if (isDisabled) return { ...style, ...disabledBtnStyle };
        if (isCheck) return { ...style, ...activeBtnStyle };
        return style;
    };

    // Container style
    const containerStyle = {
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        gap: '0', // Buttons touch each other in the image
        marginTop: '2rem',
        marginBottom: '2rem',
        flexWrap: 'wrap'
    };

    const renderButton = (label, page, isActive = false, isDisabled = false, isEllipsis = false) => {
        if (isEllipsis) {
            return (
                <div key={`ellipsis-${Math.random()}`} style={{
                    ...btnBaseStyle,
                    background: '#1e3a8a', // Darker blue for ellipsis background
                    border: '1px solid #1e3a8a',
                    cursor: 'default'
                }}>...</div>
            );
        }

        return (
            <button
                key={label}
                onClick={() => !isDisabled && onPageChange(page)}
                disabled={isDisabled}
                style={{
                    ...btnBaseStyle,
                    ...(isActive ? { background: '#93c5fd', color: '#1e3a8a' } : {}), // Active page style: light blue bg, dark text
                    ...(isDisabled ? disabledBtnStyle : {}),
                    // Specific border radius for first and last
                    ...(label === 'Birinchi' ? { borderRadius: '4px 0 0 4px' } : {}),
                    ...(label === 'Oxirgi' ? { borderRadius: '0 4px 4px 0' } : {}),
                }}
            >
                {label}
            </button>
        );
    };

    return (
        <div style={containerStyle}>
            {/* First Page */}
            {renderButton('Birinchi', 1, false, currentPage === 1)}

            {/* Prev */}
            {renderButton('<', currentPage - 1, false, currentPage === 1)}

            {/* Pages */}
            {pageNumbers.map((p, idx) => {
                if (p === '...') return renderButton('...', null, false, false, true);
                return renderButton(p, p, currentPage === p, false);
            })}

            {/* Next */}
            {renderButton('>', currentPage + 1, false, currentPage === totalPages)}

            {/* Last Page */}
            {renderButton('Oxirgi', totalPages, false, currentPage === totalPages)}
        </div>
    );
};

export default Pagination;

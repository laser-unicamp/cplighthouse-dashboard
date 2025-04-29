import React, { useEffect, useRef, useState, useLayoutEffect, CSSProperties } from "react";

const Popup = ({
    children,
    targetRef,
    onClose,
    style,
}: {
    children: React.ReactNode;
    targetRef: React.RefObject<HTMLElement>;
    onClose: () => void;
    style?: CSSProperties;
}) => {
    const popupRef = useRef<HTMLDivElement>(null);
    const [popupPosition, setPopupPosition] = useState<{ top: number; left: number }>({
        top: 0,
        left: 0,
    });

    useLayoutEffect(() => {
        if (!targetRef.current) return;

        if (popupRef.current) {
            const popupWidth = popupRef.current.offsetWidth;
            const popupHeight = popupRef.current.offsetHeight;

            const rect = targetRef.current.getBoundingClientRect();

            const top = rect.top + window.scrollY + rect.height + 10;
            const left = rect.left + window.scrollX - 200;

            const maxTop = window.innerHeight - popupHeight - 10;
            const maxLeft = window.innerWidth - popupWidth - 10;

            setPopupPosition({
                top: Math.min(top, maxTop),
                left: Math.min(left, maxLeft),
            });
        }
    }, [children, targetRef]);

    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (
                popupRef.current &&
                !popupRef.current.contains(event.target as Node) &&
                targetRef.current &&
                !targetRef.current.contains(event.target as Node)
            ) {
                onClose();
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => {
            document.removeEventListener("mousedown", handleClickOutside);
        };
    }, [onClose, targetRef]);

    if (!targetRef.current) return null;

    return (
        <div
            ref={popupRef}
            className="popup"
            style={{
                position: "absolute",
                top: popupPosition.top,
                left: popupPosition.left,
                ...style,
            }}
        >
            {children}
        </div >
    );
};

export default Popup;

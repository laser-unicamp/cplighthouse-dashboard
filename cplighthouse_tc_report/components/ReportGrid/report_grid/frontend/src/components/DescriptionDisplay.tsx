import React, { useRef, useState } from "react";
import Popup from "./Popup";

const DescriptionDisplay = ({ description }: { description: string }) => {
    const [showPopup, setShowPopup] = useState(false);
    const buttonRef = useRef(null);

    return (
        <div>
            <div
                ref={buttonRef}
                onClick={() => setShowPopup(!showPopup)}
            >
                <img src="/images/help_icon.svg" alt="?" />
            </div>
            {showPopup && (
                <Popup targetRef={buttonRef} onClose={() => setShowPopup(false)} style={{ maxWidth: "90%" }}>
                    <div style={{ textAlign: "left" }}>
                        {description}
                    </div>
                </Popup>
            )}
        </div>
    )
}

export default DescriptionDisplay
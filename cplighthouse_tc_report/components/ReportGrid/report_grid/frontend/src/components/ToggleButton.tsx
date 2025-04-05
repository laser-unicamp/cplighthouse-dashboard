import React from "react";

const ToggleButton = ({ isExpanded, onToggle }: { isExpanded: boolean; onToggle: () => void }) => {
    return (
        <button id="no-focus-outline" className="clean-button" onClick={onToggle} >
            {isExpanded ? "−" : "+"}
        </button>
    );
}

export default ToggleButton
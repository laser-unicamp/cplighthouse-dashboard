import React, { useRef, useState } from "react";
import Popup from "./Popup";
import path from "path-browserify";

const LocalizationDisplay = ({ children, locations }: { children: React.ReactNode; locations: { path: string, line: string, column: string }[] }) => {

    const [showPopup, setShowPopup] = useState(false);
    const buttonRef = useRef(null);

    const truncatePath = (source_file_path: string, maxLength = 50) => {
        if (source_file_path.length <= maxLength) return source_file_path;
        const parts = source_file_path.split(path.sep);
        if (parts.length <= 2) return source_file_path;

        const file = parts.pop()!;
        const first_directory = parts[0];
        const last_directories = [];
        let length = first_directory.length + 4;

        for (let i = parts.length - 1; i > 0; i--) {
            if (length + parts[i].length + 1 <= maxLength) {
                last_directories.unshift(parts[i]);
                length += parts[i].length + 1;
            } else {
                return `${first_directory}${path.sep}...${path.sep}${last_directories.join(path.sep)} ${path.sep} ${file}`;
            }
        }

        return `${first_directory}${path.sep}...${path.sep}${last_directories.join(path.sep)} ${path.sep} ${file}`;
    };

    return (
        <div>
            <div
                ref={buttonRef}
                onClick={() => setShowPopup(!showPopup)}
            >
                {children}
            </div>
            {showPopup && (
                <Popup targetRef={buttonRef} onClose={() => setShowPopup(false)}>
                    <div style={{ textAlign: "left" }}>
                        {locations.map((location, index) => (
                            <div className="location-display" key={index}>
                                <span className="highlight-text">Path: </span> {truncatePath(location.path)}
                                <br />
                                <div>
                                    <span className="highlight-text">Line: </span> {location.line}
                                    <span className="highlight-text" style={{ paddingLeft: "1em" }}>Column: </span> {location.column}
                                </div>
                            </div>
                        ))}
                    </div>
                </Popup>
            )}
        </div>
    );
};

export default LocalizationDisplay
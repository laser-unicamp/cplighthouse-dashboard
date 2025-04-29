import React, { useEffect, useRef, useState } from "react";
import Popup from "./Popup";

const EditButton = ({ rowIndex, rowData, onContentUpdate }: { rowIndex: number, rowData: any, onContentUpdate: (index: number, rowData: any) => void }) => {

    const [showPopup, setShowPopup] = useState(false);
    const buttonRef = useRef(null);
    const [editedData, setEditedData] = useState(rowData)
    useEffect(() => {
        setEditedData(rowData)
    }, [rowData])


    const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
        setEditedData({ ...editedData, [e.target.name]: parseInt(e.target.value) });
    };

    const handleSubmit = () => {
        onContentUpdate(rowIndex, editedData);
        setShowPopup(false);
    }

    return (
        <div>
            <button
                className="clean-button"
                ref={buttonRef}
                onClick={() => setShowPopup(!showPopup)}
            >
                ⋮
            </button>
            {showPopup && (
                <Popup targetRef={buttonRef} onClose={() => setShowPopup(false)}>
                    <div className="edit-display">
                        <p>Edit:</p>
                        <div>
                            <label>Severity</label> <select name="severity" onChange={handleChange} defaultValue={rowData.severity}>
                                <option value={1}>Low</option>
                                <option value={2}>Medium</option>
                                <option value={3}>High</option>
                                <option value={4}>Critical</option>
                            </select>
                        </div>
                        <br />
                        <div>
                            <label>Difficulty</label> <select name="difficulty" onChange={handleChange} defaultValue={rowData.difficulty}>
                                <option value={1}>Low</option>
                                <option value={2}>Medium</option>
                                <option value={3}>High</option>
                            </select>
                        </div>
                        <br />
                        <button onClick={handleSubmit} >Apply</button>
                    </div>
                </Popup>
            )}
        </div>
    );
};

export default EditButton

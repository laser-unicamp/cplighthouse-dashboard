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
                        <p>Editar:</p>
                        <div>
                            <label>Severidade</label> <select name="severity" onChange={handleChange} defaultValue={rowData.severity}>
                                <option value={1}>Baixa</option>
                                <option value={2}>Média</option>
                                <option value={3}>Alta</option>
                                <option value={4}>Crítica</option>
                            </select>
                        </div>
                        <br />
                        <div>
                            <label>Dificuldade</label> <select name="difficulty" onChange={handleChange} defaultValue={rowData.difficulty}>
                                <option value={1}>Baixa</option>
                                <option value={2}>Média</option>
                                <option value={3}>Alta</option>
                            </select>
                        </div>
                        <br />
                        <button onClick={handleSubmit} >Aplicar</button>
                    </div>
                </Popup>
            )}
        </div>
    );
};

export default EditButton

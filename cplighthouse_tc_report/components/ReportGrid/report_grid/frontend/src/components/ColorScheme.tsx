import React from "react";

const ColorScheme = ({ value, type }: { value: number; type: string }) => {
    const scheme: { [key: string]: { [key: number]: string } } = {
        "severity": {
            4: "#FF0029",
            3: "#FF963B",
            2: "#FEE465",
            1: "#00F18E",
        },
        "difficulty": {
            3: "#FF0029",
            2: "#FEE465",
            1: "#00F18E",
        }
    }
    const valueColor = scheme[type][value] || "#CCC"
    return <span
        className="color-scheme"
        style={{ backgroundColor: valueColor }}
    />
}

export default ColorScheme

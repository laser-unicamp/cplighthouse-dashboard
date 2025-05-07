import {
	Streamlit,
	withStreamlitConnection,
	ComponentProps,
} from "streamlit-component-lib"
import React, { useEffect, useState, ReactElement, useRef } from "react"
import ColorScheme from "./components/ColorScheme";
import ToggleButton from "./components/ToggleButton";
import EditButton from "./components/EditButton";
import LocalizationDisplay from "./components/LocalizationDisplay";
import "./ReportGrid.css"



function ReportGrid({ args }: ComponentProps): ReactElement {
	const { initialData, filters, search_query } = args

	const [data, setData] = useState(() => structuredClone(initialData));
	const [expandedRows, setExpandedRows] = useState<number[]>([]);
	const [expandedRequirement, setExpandedRequirements] = useState<number[]>([])

	const lastValidInitialData = useRef(structuredClone(initialData));

	useEffect(() => {
		Streamlit.setComponentValue(data)
	}, [data])

	useEffect(() => {
		if (JSON.stringify(initialData) !== JSON.stringify(lastValidInitialData.current)) {
			setData(structuredClone(initialData));
			lastValidInitialData.current = structuredClone(initialData);
		}
	}, [initialData]);


	useEffect(() => {
		Streamlit.setFrameHeight()
	}, [initialData, expandedRows, data])

	function onUpdateRow(index: number, newData: any) {
		setData((prevData: any) => {
			const updatedData = structuredClone(prevData);
			updatedData[index] = newData;
			return updatedData;
		})
	}

	function toggleIndex(setState: React.Dispatch<React.SetStateAction<number[]>>,
		index: number
	) {
		setState((prev) =>
			prev.includes(index) ? prev.filter((i) => i !== index) : [...prev, index]
		);
	}

	function toggleRow(index: number) {
		toggleIndex(setExpandedRows, index);
		setExpandedRequirements((prev) => prev.filter((i) => i != index))
	};

	function toggleRequirement(index: number) {
		toggleIndex(setExpandedRequirements, index);
	};

	const sortedData = data.sort((a: any, b: any) => {
		if (a.severity !== b.severity) {
			return b.severity - a.severity;
		}
		return a.difficulty - b.difficulty;
	});

	const filteredData = [...sortedData].filter((tc: any) => {
		return (
			(filters.severity === null || tc.severity === filters.severity) &&
			(filters.difficulty === null || tc.difficulty === filters.difficulty) &&
			(filters.category === null || tc.category === filters.category) &&
			tc.technical_challenge.toLowerCase().includes(search_query.toLowerCase())
		);
	});


	return (
		<div style={{ paddingBottom: "110px" }}>
			<table>
				<thead>
					<tr>
						<th style={{ width: "9%" }}>Severity</th>
						<th style={{ width: "9%" }}>Difficulty</th>
						<th style={{ width: "39%" }}>Technical Challenge</th>
						<th style={{ width: "16%" }}>Category</th>
						<th style={{ width: "8%" }}>Qtd</th>
						<th style={{ width: "4%" }}></th>
						<th style={{ width: "4%" }}></th>
					</tr>
				</thead>

				<tbody >
					{sortedData.map((tc: any, index: number) => {
						if (!filteredData.includes(tc)) {
							return null;
						}
						return (<React.Fragment key={index}>
							<tr>
								<td className="align-center">
									<ColorScheme value={tc.severity} type="severity" />
								</td>
								<td>
									<ColorScheme value={tc.difficulty} type="difficulty" />
								</td>
								<td>{tc.technical_challenge}</td>
								<td>
									<div className="category-display">{tc.category}</div>
								</td>
								<td className="align-center" >
									<LocalizationDisplay locations={tc.location}>
										<div className="quantity-display">{tc.quantity}</div>
									</LocalizationDisplay>
								</td>
								<td>
									<ToggleButton isExpanded={expandedRows.includes(index)} onToggle={() => toggleRow(index)} />
								</td>
								<td>
									<EditButton rowIndex={index} rowData={tc} onContentUpdate={onUpdateRow} />
								</td>

							</tr>
							{
								expandedRows.includes(index) && (
									<tr style={{ border: "none" }}>
										<td className="expanded-row" colSpan={7}>
											{tc.requirement && (
												<>
													<span className="highlight-text">Requirement:</span> {tc.requirement}
													<br />
												</>
											)}
											{tc.recommendation && (
												<>
													<span className="highlight-text">Recommendation:</span> {tc.recommendation}
												</>
											)}
											<br />

											{(tc.rec_description || tc.rec_reference) &&
												(
												<div>
												<br/>
												For more information click on the link:
													<span
														onClick={() => toggleRequirement(index)}
														style={{ color: "blue", textDecoration: "underline", cursor: "pointer" }}
													>
													{	
														<a> Addressing {tc.technical_challenge}</a>
													}
													</span>
												</div>)
											}
										</td>
									</tr>
								)
							}
							{
								(expandedRequirement.includes(index)) && (
									<tr style={{ border: "none" }}>
										<td className="expanded-row" colSpan={7}>
											<div style={{ backgroundColor: "#FEF8CA", padding: "1rem" }}>
												<b>{tc.rec_description}</b>
												<br />
												{tc.rec_reference}
											</div>
										</td>
									</tr>

								)
							}

						</React.Fragment>)
					}
					)}
				</tbody>

			</table>
		</div >
	)
}

export default withStreamlitConnection(ReportGrid)

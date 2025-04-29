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

	function toggleRow(index: number) {
		setExpandedRows((prev) =>
			prev.includes(index) ? prev.filter((i) => i !== index) : [...prev, index]
		);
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
						<th style={{ width: "9%" }}>Severidade</th>
						<th style={{ width: "9%" }}>Dificuldade</th>
						<th style={{ width: "39%" }}>Technical Challenge</th>
						<th style={{ width: "16%" }}>Categoria</th>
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
								<td>
									<div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
										{tc.technical_challenge}
										<DescriptionDisplay description={tc.description} />
									</div>
								</td>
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
											{tc.recommendation && (
												<>
													<span className="highlight-text">Requisito:</span> {tc.recommendation}
													<br />
												</>
											)}
											{tc.requirement && (
												<>
													<span className="highlight-text">Recomendação:</span> {tc.requirement}
												</>
											)}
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

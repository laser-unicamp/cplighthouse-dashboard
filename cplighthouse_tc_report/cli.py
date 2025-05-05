import typer
import subprocess
from pathlib import Path
from rich.console import Console

app = typer.Typer()
console = Console()
report_grid_path = (
    Path("cplighthouse_tc_report")
    / "components"
    / "ReportGrid"
    / "report_grid"
    / "frontend"
)


@app.command()
def main(report_path: Path):
    if not report_path.exists():
        console.print(
            f"[bold red]The file {report_path} does not exist.[/bold red]"
        )
        raise typer.Exit(1)

    if report_path.suffix != ".json":
        console.print(
            f"[bold red]The path{report_path} does not point to a JSON file.[/bold red]"
        )
        raise typer.Exit(1)

    with console.status(
        "[bold blue]Installing frontend dependencies...[/bold blue]",
        spinner="dots",
    ):
        subprocess.Popen(["npm", "install"], cwd=report_grid_path).wait()

    console.print("[blue]Starting frontend components...[/blue]")
    subprocess.Popen(
        ["npm", "run", "start"],
        cwd=report_grid_path,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    console.print("[cyan]Launching report dashboard...[/cyan]")
    subprocess.run(
        [
            "streamlit",
            "run",
            "cplighthouse_tc_report/app.py",
            "--",
            str(report_path),
        ]
    )


if __name__ == "__main__":
    app()

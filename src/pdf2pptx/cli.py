"""
Command-line interface for pdf2pptx-ultra.
"""

from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from pdf2pptx import Converter, Config

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="pdf2pptx")
def cli():
    """Convert AI-generated PDF reports to editable PowerPoint files."""
    pass


@cli.command()
@click.argument("input", type=click.Path(exists=True))
@click.option("-o", "--output", type=click.Path(), help="Output PPTX file path")
@click.option("-c", "--config", type=click.Path(exists=True), help="Config YAML file")
@click.option("--dpi", type=int, default=300, help="Background render DPI (default: 300)")
@click.option("--ai-chart", is_flag=True, help="Enable AI chart recognition")
@click.option("--high-quality", is_flag=True, help="High quality mode (higher DPI)")
@click.option("--validate", is_flag=True, default=True, help="Validate output")
@click.option("--report", is_flag=True, help="Print conversion report")
def convert(
    input: str,
    output: Optional[str],
    config: Optional[str],
    dpi: int,
    ai_chart: bool,
    high_quality: bool,
    validate: bool,
    report: bool,
):
    """Convert a PDF file to PPTX."""
    input_path = Path(input)
    output_path = Path(output) if output else input_path.with_suffix(".pptx")

    # Load configuration
    cfg = Config()
    if config:
        cfg = Config.from_yaml(config)
    
    # Override with CLI options
    if high_quality:
        cfg.conversion.dpi = 600
    else:
        cfg.conversion.dpi = dpi
    cfg.conversion.enable_ai_chart = ai_chart
    cfg.output.validate = validate

    # Run conversion
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Converting PDF to PPTX...", total=None)
        
        converter = Converter(config=cfg)
        result = converter.convert(input_path, output_path)
        
        progress.remove_task(task)

    # Show result
    if result.success:
        console.print(f"[green]✓[/green] Converted: {result.output_path}")
        console.print(f"  Pages: {result.page_count}, Text blocks: {result.text_count}")
        
        if report:
            console.print("\n" + result.report)
    else:
        console.print(f"[red]✗[/red] Conversion failed")
        for warning in result.warnings:
            console.print(f"  [yellow]Warning:[/yellow] {warning}")


@cli.command()
@click.argument("input_dir", type=click.Path(exists=True, file_okay=False))
@click.option("-o", "--output-dir", type=click.Path(), required=True, help="Output directory")
@click.option("-c", "--config", type=click.Path(exists=True), help="Config YAML file")
@click.option("--ai-chart", is_flag=True, help="Enable AI chart recognition")
@click.option("--parallel", type=int, default=1, help="Parallel conversion threads")
def batch(
    input_dir: str,
    output_dir: str,
    config: Optional[str],
    ai_chart: bool,
    parallel: int,
):
    """Convert all PDF files in a directory."""
    input_path = Path(input_dir)
    output_path = Path(output_dir)

    # Find PDF files
    pdf_files = list(input_path.glob("*.pdf"))
    
    if not pdf_files:
        console.print("[yellow]No PDF files found[/yellow]")
        return

    console.print(f"Found {len(pdf_files)} PDF files")

    # Load configuration
    cfg = Config()
    if config:
        cfg = Config.from_yaml(config)
    cfg.conversion.enable_ai_chart = ai_chart

    # Run batch conversion
    converter = Converter(config=cfg)
    
    with Progress(console=console) as progress:
        task = progress.add_task("Converting...", total=len(pdf_files))
        
        results = []
        for pdf_file in pdf_files:
            out_file = output_path / pdf_file.with_suffix(".pptx").name
            try:
                result = converter.convert(pdf_file, out_file)
            except Exception as e:
                result = ConversionResult(
                    success=False,
                    output_path=str(out_file),
                    page_count=0,
                    warnings=[str(e)],
                )
            results.append(result)
            progress.advance(task)

    # Summary table
    table = Table(title="Conversion Summary")
    table.add_column("File", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Pages", justify="right")
    
    success_count = 0
    for result in results:
        status = "[green]✓[/green]" if result.success else "[red]✗[/red]"
        if result.success:
            success_count += 1
        table.add_row(
            Path(result.output_path).name,
            status,
            str(result.page_count),
        )
    
    console.print(table)
    console.print(f"\n[green]{success_count}[/green]/{len(results)} conversions successful")


def main():
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()

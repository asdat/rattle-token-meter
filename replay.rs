include!("build/meter.rs");
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<u64> = std::env::args()
        .skip(1)
        .map(|s| s.parse())
        .collect::<Result<_, _>>()?;
    if !args.is_empty() {
        return Err("expected no arguments".into());
    }
    for line in std::io::stdin().lines() {
        let line = line?;
        let row: [u64; 6] = line
            .split_whitespace()
            .map(|s| s.parse())
            .collect::<Result<Vec<_>, _>>()?
            .try_into()
            .map_err(|_| "expected 6 fields")?;
        let [input, cached, output, r, c, w] = row;
        let (n, x, y, z, total, ok) = step(input, cached, output, r, c, w);
        println!("ok={ok} uncached={n} regular={x} cached={y} output={z} total={total}");
    }
    Ok(())
}

include!("build/quota.rs");
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<u64> = std::env::args()
        .skip(1)
        .map(|s| s.parse())
        .collect::<Result<_, _>>()?;
    if args.len() < 2 {
        return Err("expected pool and allowances".into());
    }
    let mut pool = args[0];
    let mut agents: Vec<_> = args[1..].iter().map(|&v| (v, 0)).collect();
    for line in std::io::stdin().lines() {
        let line = line?;
        let row: [u64; 4] = line
            .split_whitespace()
            .map(|s| s.parse())
            .collect::<Result<Vec<_>, _>>()?
            .try_into()
            .map_err(|_| "expected 4 fields")?;
        let [agent, id, cost, ceiling] = row;
        let state = agents
            .get_mut(usize::try_from(agent)?)
            .ok_or("unknown agent")?;
        let (own, next, high, debit, draw, ok) = step(state.0, pool, state.1, id, cost, ceiling);
        *state = (own, high);
        pool = next;
        println!(
            "agent={agent} ok={ok} private={debit} shared={draw} left={own} pool={pool} last={high}"
        );
    }
    Ok(())
}

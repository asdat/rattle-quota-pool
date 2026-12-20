include!("../build/quota.rs");
fn main() {
    let grid = [0u64, 1, 2, u64::MAX - 1, u64::MAX];
    let mut count = 0;
    for personal in grid {
        for shared in grid {
            for last in grid {
                for id in grid {
                    for cost in grid {
                        for ceiling in grid {
                            let funds = u128::from(personal) + u128::from(shared.min(ceiling));
                            let expected = if id > last && cost != 0 && u128::from(cost) <= funds {
                                let draw = cost.saturating_sub(personal);
                                (
                                    personal.saturating_sub(cost),
                                    shared - draw,
                                    id,
                                    cost - draw,
                                    draw,
                                    1,
                                )
                            } else {
                                (personal, shared, last, 0, 0, 0)
                            };
                            assert_eq!(step(personal, shared, last, id, cost, ceiling), expected);
                            count += 1;
                        }
                    }
                }
            }
        }
    }
    println!("{count} reference cases passed");
}

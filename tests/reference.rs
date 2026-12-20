include!("../build/meter.rs");
fn main() {
    let grid = [
        0u64,
        1,
        2,
        999999999,
        1000000000,
        1000000001,
        u64::MAX - 1,
        u64::MAX,
    ];
    let mut count = 0;
    for input in grid {
        for cached in grid {
            for output in grid {
                for regular_rate in grid {
                    for cache_rate in grid {
                        for output_rate in grid {
                            let b = 1_000_000_000;
                            let expected = if cached <= input
                                && [input, output, regular_rate, cache_rate, output_rate]
                                    .into_iter()
                                    .all(|v| v <= b)
                            {
                                let n = input - cached;
                                let regular = u128::from(n) * u128::from(regular_rate);
                                let cache = u128::from(cached) * u128::from(cache_rate);
                                let generated = u128::from(output) * u128::from(output_rate);
                                (
                                    n,
                                    regular as u64,
                                    cache as u64,
                                    generated as u64,
                                    u64::try_from(regular + cache + generated).unwrap(),
                                    1,
                                )
                            } else {
                                (0, 0, 0, 0, 0, 0)
                            };
                            assert_eq!(
                                step(input, cached, output, regular_rate, cache_rate, output_rate),
                                expected
                            );
                            count += 1;
                        }
                    }
                }
            }
        }
    }
    println!("{count} reference cases passed");
}

use std::collections::{BTreeSet, HashMap};
use std::ops::Bound::Excluded;
use std::ops::Bound::Unbounded;

struct Solution;
impl Solution {
pub fn avoid_flood(rains: Vec<i32>) -> Vec<i32> {
    let mut dry_days: BTreeSet<usize> = BTreeSet::new();
        let mut last_rain_day: HashMap<i32, usize> = HashMap::new();
        let mut ans: Vec<i32> = vec![1; rains.len()];
        for (day, lake) in rains.iter().enumerate() {
            if *lake == 0 {
                dry_days.insert(day);
            } else {
                ans[day] = -1;
                if let Some(&prev_day) = last_rain_day.get(lake) {
                    let Some(dry_day) = dry_days.range((Excluded(prev_day), Unbounded)).next().copied() else {
                        return vec![];
                    };
                    dry_days.remove(&dry_day);
                    ans[dry_day] = *lake;
                }
                last_rain_day.insert(*lake, day);
            }
        }
        ans
    }
}

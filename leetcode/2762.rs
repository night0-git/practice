struct Solution;
use std::collections::BTreeMap;

impl Solution {
    pub fn continuous_subarrays(nums: Vec<i32>) -> i64 {
        let mut map = BTreeMap::<i32, usize>::new();
        let mut l: usize = 0;
        let mut count: i64 = 0;
        for r in 0..nums.len() {
            *map.entry(nums[r]).or_insert(0) += 1;
            while l <= r {
                let min = *map.first_key_value().unwrap().0;
                let max = *map.last_key_value().unwrap().0;
                if max - min <= 2 {
                    count += (r - l + 1) as i64;
                    break;
                }
                *map.entry(nums[l]).or_insert(0) -= 1;
                if *map.get(&nums[l]).unwrap() == 0 {
                    map.remove(&nums[l]);
                }
                l += 1;
            }
        }
        count
    }
}

fn main() {
    assert_eq!(Solution::continuous_subarrays(vec![5, 4, 2, 4]), 8);
    assert_eq!(Solution::continuous_subarrays(vec![1, 2, 3]), 6);
    assert_eq!(
        Solution::continuous_subarrays(vec![
            65, 66, 67, 66, 66, 65, 64, 65, 65, 64
        ]),
        43
    );
}

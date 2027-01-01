// Tiruan StrategyCtx untuk test/test_strategies.py. Strategi Rust ditempel sebagai modul di penanda STRATEGIES.
// Indikator dibaca dari tabel skenario, bukan dihitung, supaya ketiga bahasa menerima angka yang sama persis.
#![allow(unused)]
use std::collections::HashMap;

pub struct StrategyCtx {
    rows: Vec<Vec<f64>>,
    keys: HashMap<String, usize>,
    mem: HashMap<String, f64>,
    i: usize,
    pos: i32,
    entry_bar: usize,
    acts: Vec<&'static str>,
}

impl StrategyCtx {
    fn at(&self, key: &str, off: i64) -> f64 {
        assert!(off >= 0, "look-ahead: {key}");
        let col = *self.keys.get(key).unwrap_or_else(|| panic!("indikator tak dikenal: {key}"));
        self.rows[self.i - off as usize][col]
    }
    pub fn bar_index(&self) -> f64 { self.i as f64 }
    pub fn close(&self) -> f64 { self.at("close", 0) }
    pub fn high(&self) -> f64 { self.at("high", 0) }
    pub fn low(&self) -> f64 { self.at("low", 0) }
    pub fn volume(&self) -> f64 { self.at("volume", 0) }
    pub fn close_at(&self, o: i64) -> f64 { self.at("close", o) }
    pub fn high_at(&self, o: i64) -> f64 { self.at("high", o) }
    pub fn low_at(&self, o: i64) -> f64 { self.at("low", o) }
    pub fn volume_at(&self, o: i64) -> f64 { self.at("volume", o) }
    pub fn highest_at(&self, p: i64, o: i64) -> f64 { (o..o + p).map(|k| self.at("high", k)).fold(f64::MIN, f64::max) }
    pub fn lowest_at(&self, p: i64, o: i64) -> f64 { (o..o + p).map(|k| self.at("low", k)).fold(f64::MAX, f64::min) }
    pub fn ema(&self, p: i64) -> f64 { self.ema_at(p, 0) }
    pub fn ema_at(&self, p: i64, o: i64) -> f64 { self.at(&format!("ema:{p}"), o) }
    pub fn adx(&self, p: i64) -> f64 { self.at(&format!("adx:{p}"), 0) }
    pub fn plus_di(&self, p: i64) -> f64 { self.at(&format!("plus_di:{p}"), 0) }
    pub fn minus_di(&self, p: i64) -> f64 { self.at(&format!("minus_di:{p}"), 0) }
    pub fn volume_sma(&self, p: i64) -> f64 { self.at(&format!("volume_sma:{p}"), 0) }
    pub fn atr(&self, p: i64) -> f64 { self.at(&format!("atr:{p}"), 0) }
    pub fn mfi(&self, p: i64) -> f64 { self.at(&format!("mfi:{p}"), 0) }
    pub fn vwap(&self, p: i64) -> f64 { self.at(&format!("vwap:{p}"), 0) }
    pub fn stdev(&self, p: i64) -> f64 { self.at(&format!("stdev:{p}"), 0) }
    pub fn rsi(&self, p: i64) -> f64 { self.at(&format!("rsi:{p}"), 0) }
    pub fn prev_rsi(&self, p: i64) -> f64 { self.at(&format!("rsi:{p}"), 1) }
    pub fn supertrend_dir(&self, p: i64, m: f64) -> f64 { self.at(&format!("supertrend_dir:{p},{m:?}"), 0) }
    pub fn bb_upper(&self, p: i64, m: f64) -> f64 { self.at(&format!("bb_upper:{p},{m:?}"), 0) }
    pub fn bb_lower(&self, p: i64, m: f64) -> f64 { self.at(&format!("bb_lower:{p},{m:?}"), 0) }
    pub fn keltner_upper(&self, p: i64, m: f64) -> f64 { self.at(&format!("keltner_upper:{p},{m:?}"), 0) }
    pub fn keltner_lower(&self, p: i64, m: f64) -> f64 { self.at(&format!("keltner_lower:{p},{m:?}"), 0) }
    pub fn macd_hist(&self, f: i64, s: i64, g: i64) -> f64 { self.at(&format!("macd_hist:{f},{s},{g}"), 0) }
    pub fn crossover(&self, a: f64, b: f64, pa: f64, pb: f64) -> bool { pa <= pb && a > b }
    pub fn crossunder(&self, a: f64, b: f64, pa: f64, pb: f64) -> bool { pa >= pb && a < b }
    pub fn get(&self, k: &str, d: f64) -> f64 { *self.mem.get(k).unwrap_or(&d) }
    pub fn set(&mut self, k: &str, v: f64) { self.mem.insert(k.to_string(), v); }
    pub fn is_long(&self) -> f64 { (self.pos > 0) as i32 as f64 }
    pub fn is_short(&self) -> f64 { (self.pos < 0) as i32 as f64 }
    pub fn bars_in_trade(&self) -> f64 { if self.pos == 0 { 0.0 } else { (self.i - self.entry_bar) as f64 } }
    pub fn enter_long(&mut self) { self.acts.push("enter_long"); }
    pub fn exit_long(&mut self) { self.acts.push("exit_long"); }
    pub fn enter_short(&mut self) { self.acts.push("enter_short"); }
    pub fn exit_short(&mut self) { self.acts.push("exit_short"); }
}

/*STRATEGIES*/

fn main() {
    let text = std::fs::read_to_string(std::env::args().nth(1).unwrap()).unwrap();
    let mut lines = text.lines();
    while let Some(head) = lines.next() {
        let (name, n) = head.split_once(' ').unwrap();
        let keys = lines.next().unwrap().split(' ').enumerate().map(|(i, k)| (k.to_string(), i)).collect();
        let rows: Vec<Vec<f64>> = (0..n.parse::<usize>().unwrap())
            .map(|_| lines.next().unwrap().split(' ').map(|v| v.parse().unwrap()).collect())
            .collect();
        let total = rows.len();
        let mut ctx = StrategyCtx { rows, keys, mem: HashMap::new(), i: 0, pos: 0, entry_bar: 0, acts: vec![] };
        let mut out = vec![];
        for i in 0..total {
            ctx.i = i;
            run(name, &mut ctx);
            // Aksi baru berlaku setelah bar selesai, sama seperti di tiruan Python dan Pine.
            for a in std::mem::take(&mut ctx.acts) {
                out.push(format!("{i}:{a}"));
                match a {
                    "enter_long" => { ctx.pos = 1; ctx.entry_bar = i; }
                    "enter_short" => { ctx.pos = -1; ctx.entry_bar = i; }
                    _ => ctx.pos = 0,
                }
            }
        }
        println!("{}", out.join(" "));
    }
}

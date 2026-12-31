//! A small reader for KiCad's S-expression files. It keeps line numbers for
//! diagnostics and rejects malformed structure; meaning is left to callers.

use super::SchematicError;

/// Far deeper than any KiCad file, and shallow enough that dropping or
/// walking a tree cannot exhaust the stack.
const MAX_DEPTH: usize = 256;

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Kind {
    /// A bare or quoted token; quoting carries no meaning in these formats.
    Atom(String),
    List(Vec<Node>),
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Node {
    pub kind: Kind,
    /// 1-based line of the token or opening parenthesis.
    pub line: u32,
}

impl Node {
    pub fn atom(&self) -> Option<&str> {
        match &self.kind {
            Kind::Atom(text) => Some(text),
            Kind::List(_) => None,
        }
    }

    pub fn items(&self) -> &[Node] {
        match &self.kind {
            Kind::Atom(_) => &[],
            Kind::List(items) => items,
        }
    }

    /// The leading token of a list: `pin` for `(pin …)`.
    pub fn head(&self) -> &str {
        self.items().first().and_then(Node::atom).unwrap_or("")
    }

    /// The `index`-th item after the head, when it is a token.
    pub fn arg(&self, index: usize) -> Option<&str> {
        self.items().get(index + 1).and_then(Node::atom)
    }

    pub fn children<'a>(&'a self, head: &'a str) -> impl Iterator<Item = &'a Node> + 'a {
        self.items().iter().filter(move |n| n.head() == head)
    }

    pub fn child<'a>(&'a self, head: &'a str) -> Option<&'a Node> {
        self.children(head).next()
    }

    /// The first token of child `head`: `"R1"` for `(reference "R1")`.
    pub fn text<'a>(&'a self, head: &'a str) -> Option<&'a str> {
        self.child(head).and_then(|n| n.arg(0))
    }

    /// The first token of child `head`, required.
    pub fn need<'a>(&'a self, head: &'a str) -> Result<&'a str, SchematicError> {
        self.text(head)
            .ok_or_else(|| self.error(format!("`({} …)` has no `({head} …)`", self.head())))
    }

    pub fn error(&self, message: impl std::fmt::Display) -> SchematicError {
        SchematicError::new(format!("line {}: {}", self.line, message))
    }
}

/// Parse a file holding exactly one top-level list.
pub fn parse(text: &str) -> Result<Node, SchematicError> {
    let fail = |line: u32, what: &str| {
        Err(SchematicError::new(format!(
            "line {line}: malformed S-expression: {what}"
        )))
    };
    let bytes = text.as_bytes();
    let mut open: Vec<(u32, Vec<Node>)> = Vec::new();
    let mut root: Option<Node> = None;
    let mut line = 1u32;
    let mut i = 0usize;
    while i < bytes.len() {
        let c = bytes[i];
        if c == b'\n' {
            line += 1;
            i += 1;
            continue;
        }
        if c.is_ascii_whitespace() || (i == 0 && text.starts_with('\u{feff}')) {
            i += if c.is_ascii_whitespace() { 1 } else { 3 };
            continue;
        }
        if root.is_some() {
            return fail(line, "unexpected text after the closing `)`");
        }
        let node = match c {
            b'(' => {
                if open.len() >= MAX_DEPTH {
                    return fail(line, "lists are nested too deeply");
                }
                open.push((line, Vec::new()));
                i += 1;
                continue;
            }
            b')' => {
                i += 1;
                match open.pop() {
                    Some((line, items)) => Node {
                        kind: Kind::List(items),
                        line,
                    },
                    None => return fail(line, "`)` without a matching `(`"),
                }
            }
            b'"' => {
                let start = line;
                let (value, next) = match quoted(text, i + 1) {
                    Ok(read) => read,
                    Err(what) => return fail(start, what),
                };
                i = next;
                Node {
                    kind: Kind::Atom(value),
                    line: start,
                }
            }
            _ => {
                let start = i;
                while i < bytes.len()
                    && !bytes[i].is_ascii_whitespace()
                    && !matches!(bytes[i], b'(' | b')' | b'"')
                {
                    i += 1;
                }
                Node {
                    kind: Kind::Atom(text[start..i].to_string()),
                    line,
                }
            }
        };
        match open.last_mut() {
            Some((_, items)) => items.push(node),
            None if node.atom().is_some() => return fail(node.line, "expected `(`"),
            None => root = Some(node),
        }
    }
    if let Some((line, _)) = open.last() {
        return fail(*line, "`(` is never closed");
    }
    match root {
        Some(root) => Ok(root),
        None => fail(line, "the file is empty"),
    }
}

/// Read a quoted token whose opening quote is just before `i`. Returns the
/// unescaped text and the index after the closing quote.
///
/// A string must end on the line it starts on: KiCad refuses to open a file
/// with a line feed inside quotes, even after a backslash. It does accept
/// every other raw control character there, so those are kept.
fn quoted(text: &str, mut i: usize) -> Result<(String, usize), &'static str> {
    const UNTERMINATED: &str = "unterminated string";
    const LINE_BREAK: &str =
        "line break inside a quoted string, which KiCad cannot open; write it as `\\n`";
    const ESCAPE: &str = "invalid escape in a string";
    let bytes = text.as_bytes();
    let mut out: Vec<u8> = Vec::new();
    loop {
        match *bytes.get(i).ok_or(UNTERMINATED)? {
            b'"' => return Ok((String::from_utf8(out).map_err(|_| ESCAPE)?, i + 1)),
            b'\n' => return Err(LINE_BREAK),
            b'\\' => {
                let escape = *bytes.get(i + 1).ok_or(UNTERMINATED)?;
                i += 2;
                match escape {
                    b'n' => out.push(b'\n'),
                    b'r' => out.push(b'\r'),
                    b't' => out.push(b'\t'),
                    b'a' => out.push(7),
                    b'b' => out.push(8),
                    b'f' => out.push(12),
                    b'v' => out.push(11),
                    b'x' | b'0'..=b'7' => {
                        let (radix, max) = if escape == b'x' { (16, 2) } else { (8, 3) };
                        let start = if escape == b'x' { i } else { i - 1 };
                        let mut end = start;
                        while end < start + max
                            && bytes.get(end).is_some_and(|b| (*b as char).is_digit(radix))
                        {
                            end += 1;
                        }
                        let digits = text.get(start..end).ok_or(ESCAPE)?;
                        out.push(u8::from_str_radix(digits, radix).map_err(|_| ESCAPE)?);
                        i = end;
                    }
                    b'\n' => return Err(LINE_BREAK),
                    other => out.push(other),
                }
            }
            c => {
                out.push(c);
                i += 1;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn reads_nested_lists_strings_and_lines() {
        let n = parse("(a (b \"x \\\"y\\\" \\\\ \\u00b5\\n\")\n  (c 1.5 -2)\n  (b z))\n");
        // `\u` is not a KiCad escape: the character stands for itself.
        let n = n.unwrap();
        assert_eq!(n.head(), "a");
        assert_eq!(n.text("b"), Some("x \"y\" \\ u00b5\n"));
        assert_eq!(n.child("c").unwrap().line, 2);
        assert_eq!(n.child("c").unwrap().arg(1), Some("-2"));
        assert_eq!(n.children("b").count(), 2);
        assert_eq!(parse("(a \"\\316\\251 Ω\")").unwrap().arg(0), Some("Ω Ω"));
        assert!(n.need("zz").unwrap_err().to_string().contains("(zz"));
    }

    #[test]
    fn malformed_structure_is_an_error_with_a_line() {
        for (src, line, what) in [
            ("(a\n (b)", 1, "never closed"),
            ("(a))", 1, "after the closing"),
            (")", 1, "without a matching"),
            ("(a\n \"x)", 2, "unterminated"),
            ("(a\n \"x\ny\")", 2, "line break inside"),
            ("(a \"x\r\ny\")", 1, "line break inside"),
            ("(a \"x\\\ny\")", 1, "line break inside"),
            ("(a) (b)", 1, "after the closing"),
            ("abc", 1, "expected `(`"),
            (" \n", 2, "empty"),
            ("(a \"\\xff\")", 1, "invalid escape"),
        ] {
            let e = parse(src).unwrap_err().to_string();
            assert!(
                e.starts_with(&format!("line {line}:")) && e.contains(what),
                "{src:?}: {e}"
            );
        }
        // KiCad opens these.
        let n = parse("(a \"x\\ny\tz\rw\u{1}\")").unwrap();
        assert_eq!(n.arg(0), Some("x\ny\tz\rw\u{1}"));
        let deep = "(".repeat(100_000);
        assert!(parse(&deep).unwrap_err().to_string().contains("nested"));
    }
}

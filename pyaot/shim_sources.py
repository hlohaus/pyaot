"""Embedded standard-library shim sources for pyaot.

These modules are written in the pyaot-supported Python subset and are
compiled into the program like local modules when imported. They are
not importable by CPython as part of pyaot itself; the strings below
are source code for the *compiled* program.
"""

_HTML_ENTITIES = r'''
html5 = {
    'AElig': 'Æ',
    'AElig;': 'Æ',
    'AMP': '&',
    'AMP;': '&',
    'Aacute': 'Á',
    'Aacute;': 'Á',
    'Abreve;': 'Ă',
    'Acirc': 'Â',
    'Acirc;': 'Â',
    'Acy;': 'А',
    'Afr;': '𝔄',
    'Agrave': 'À',
    'Agrave;': 'À',
    'Alpha;': 'Α',
    'Amacr;': 'Ā',
    'And;': '⩓',
    'Aogon;': 'Ą',
    'Aopf;': '𝔸',
    'ApplyFunction;': '\u2061',
    'Aring': 'Å',
    'Aring;': 'Å',
    'Ascr;': '𝒜',
    'Assign;': '≔',
    'Atilde': 'Ã',
    'Atilde;': 'Ã',
    'Auml': 'Ä',
    'Auml;': 'Ä',
    'Backslash;': '∖',
    'Barv;': '⫧',
    'Barwed;': '⌆',
    'Bcy;': 'Б',
    'Because;': '∵',
    'Bernoullis;': 'ℬ',
    'Beta;': 'Β',
    'Bfr;': '𝔅',
    'Bopf;': '𝔹',
    'Breve;': '˘',
    'Bscr;': 'ℬ',
    'Bumpeq;': '≎',
    'CHcy;': 'Ч',
    'COPY': '©',
    'COPY;': '©',
    'Cacute;': 'Ć',
    'Cap;': '⋒',
    'CapitalDifferentialD;': 'ⅅ',
    'Cayleys;': 'ℭ',
    'Ccaron;': 'Č',
    'Ccedil': 'Ç',
    'Ccedil;': 'Ç',
    'Ccirc;': 'Ĉ',
    'Cconint;': '∰',
    'Cdot;': 'Ċ',
    'Cedilla;': '¸',
    'CenterDot;': '·',
    'Cfr;': 'ℭ',
    'Chi;': 'Χ',
    'CircleDot;': '⊙',
    'CircleMinus;': '⊖',
    'CirclePlus;': '⊕',
    'CircleTimes;': '⊗',
    'ClockwiseContourIntegral;': '∲',
    'CloseCurlyDoubleQuote;': '”',
    'CloseCurlyQuote;': '’',
    'Colon;': '∷',
    'Colone;': '⩴',
    'Congruent;': '≡',
    'Conint;': '∯',
    'ContourIntegral;': '∮',
    'Copf;': 'ℂ',
    'Coproduct;': '∐',
    'CounterClockwiseContourIntegral;': '∳',
    'Cross;': '⨯',
    'Cscr;': '𝒞',
    'Cup;': '⋓',
    'CupCap;': '≍',
    'DD;': 'ⅅ',
    'DDotrahd;': '⤑',
    'DJcy;': 'Ђ',
    'DScy;': 'Ѕ',
    'DZcy;': 'Џ',
    'Dagger;': '‡',
    'Darr;': '↡',
    'Dashv;': '⫤',
    'Dcaron;': 'Ď',
    'Dcy;': 'Д',
    'Del;': '∇',
    'Delta;': 'Δ',
    'Dfr;': '𝔇',
    'DiacriticalAcute;': '´',
    'DiacriticalDot;': '˙',
    'DiacriticalDoubleAcute;': '˝',
    'DiacriticalGrave;': '`',
    'DiacriticalTilde;': '˜',
    'Diamond;': '⋄',
    'DifferentialD;': 'ⅆ',
    'Dopf;': '𝔻',
    'Dot;': '¨',
    'DotDot;': '⃜',
    'DotEqual;': '≐',
    'DoubleContourIntegral;': '∯',
    'DoubleDot;': '¨',
    'DoubleDownArrow;': '⇓',
    'DoubleLeftArrow;': '⇐',
    'DoubleLeftRightArrow;': '⇔',
    'DoubleLeftTee;': '⫤',
    'DoubleLongLeftArrow;': '⟸',
    'DoubleLongLeftRightArrow;': '⟺',
    'DoubleLongRightArrow;': '⟹',
    'DoubleRightArrow;': '⇒',
    'DoubleRightTee;': '⊨',
    'DoubleUpArrow;': '⇑',
    'DoubleUpDownArrow;': '⇕',
    'DoubleVerticalBar;': '∥',
    'DownArrow;': '↓',
    'DownArrowBar;': '⤓',
    'DownArrowUpArrow;': '⇵',
    'DownBreve;': '̑',
    'DownLeftRightVector;': '⥐',
    'DownLeftTeeVector;': '⥞',
    'DownLeftVector;': '↽',
    'DownLeftVectorBar;': '⥖',
    'DownRightTeeVector;': '⥟',
    'DownRightVector;': '⇁',
    'DownRightVectorBar;': '⥗',
    'DownTee;': '⊤',
    'DownTeeArrow;': '↧',
    'Downarrow;': '⇓',
    'Dscr;': '𝒟',
    'Dstrok;': 'Đ',
    'ENG;': 'Ŋ',
    'ETH': 'Ð',
    'ETH;': 'Ð',
    'Eacute': 'É',
    'Eacute;': 'É',
    'Ecaron;': 'Ě',
    'Ecirc': 'Ê',
    'Ecirc;': 'Ê',
    'Ecy;': 'Э',
    'Edot;': 'Ė',
    'Efr;': '𝔈',
    'Egrave': 'È',
    'Egrave;': 'È',
    'Element;': '∈',
    'Emacr;': 'Ē',
    'EmptySmallSquare;': '◻',
    'EmptyVerySmallSquare;': '▫',
    'Eogon;': 'Ę',
    'Eopf;': '𝔼',
    'Epsilon;': 'Ε',
    'Equal;': '⩵',
    'EqualTilde;': '≂',
    'Equilibrium;': '⇌',
    'Escr;': 'ℰ',
    'Esim;': '⩳',
    'Eta;': 'Η',
    'Euml': 'Ë',
    'Euml;': 'Ë',
    'Exists;': '∃',
    'ExponentialE;': 'ⅇ',
    'Fcy;': 'Ф',
    'Ffr;': '𝔉',
    'FilledSmallSquare;': '◼',
    'FilledVerySmallSquare;': '▪',
    'Fopf;': '𝔽',
    'ForAll;': '∀',
    'Fouriertrf;': 'ℱ',
    'Fscr;': 'ℱ',
    'GJcy;': 'Ѓ',
    'GT': '>',
    'GT;': '>',
    'Gamma;': 'Γ',
    'Gammad;': 'Ϝ',
    'Gbreve;': 'Ğ',
    'Gcedil;': 'Ģ',
    'Gcirc;': 'Ĝ',
    'Gcy;': 'Г',
    'Gdot;': 'Ġ',
    'Gfr;': '𝔊',
    'Gg;': '⋙',
    'Gopf;': '𝔾',
    'GreaterEqual;': '≥',
    'GreaterEqualLess;': '⋛',
    'GreaterFullEqual;': '≧',
    'GreaterGreater;': '⪢',
    'GreaterLess;': '≷',
    'GreaterSlantEqual;': '⩾',
    'GreaterTilde;': '≳',
    'Gscr;': '𝒢',
    'Gt;': '≫',
    'HARDcy;': 'Ъ',
    'Hacek;': 'ˇ',
    'Hat;': '^',
    'Hcirc;': 'Ĥ',
    'Hfr;': 'ℌ',
    'HilbertSpace;': 'ℋ',
    'Hopf;': 'ℍ',
    'HorizontalLine;': '─',
    'Hscr;': 'ℋ',
    'Hstrok;': 'Ħ',
    'HumpDownHump;': '≎',
    'HumpEqual;': '≏',
    'IEcy;': 'Е',
    'IJlig;': 'Ĳ',
    'IOcy;': 'Ё',
    'Iacute': 'Í',
    'Iacute;': 'Í',
    'Icirc': 'Î',
    'Icirc;': 'Î',
    'Icy;': 'И',
    'Idot;': 'İ',
    'Ifr;': 'ℑ',
    'Igrave': 'Ì',
    'Igrave;': 'Ì',
    'Im;': 'ℑ',
    'Imacr;': 'Ī',
    'ImaginaryI;': 'ⅈ',
    'Implies;': '⇒',
    'Int;': '∬',
    'Integral;': '∫',
    'Intersection;': '⋂',
    'InvisibleComma;': '\u2063',
    'InvisibleTimes;': '\u2062',
    'Iogon;': 'Į',
    'Iopf;': '𝕀',
    'Iota;': 'Ι',
    'Iscr;': 'ℐ',
    'Itilde;': 'Ĩ',
    'Iukcy;': 'І',
    'Iuml': 'Ï',
    'Iuml;': 'Ï',
    'Jcirc;': 'Ĵ',
    'Jcy;': 'Й',
    'Jfr;': '𝔍',
    'Jopf;': '𝕁',
    'Jscr;': '𝒥',
    'Jsercy;': 'Ј',
    'Jukcy;': 'Є',
    'KHcy;': 'Х',
    'KJcy;': 'Ќ',
    'Kappa;': 'Κ',
    'Kcedil;': 'Ķ',
    'Kcy;': 'К',
    'Kfr;': '𝔎',
    'Kopf;': '𝕂',
    'Kscr;': '𝒦',
    'LJcy;': 'Љ',
    'LT': '<',
    'LT;': '<',
    'Lacute;': 'Ĺ',
    'Lambda;': 'Λ',
    'Lang;': '⟪',
    'Laplacetrf;': 'ℒ',
    'Larr;': '↞',
    'Lcaron;': 'Ľ',
    'Lcedil;': 'Ļ',
    'Lcy;': 'Л',
    'LeftAngleBracket;': '⟨',
    'LeftArrow;': '←',
    'LeftArrowBar;': '⇤',
    'LeftArrowRightArrow;': '⇆',
    'LeftCeiling;': '⌈',
    'LeftDoubleBracket;': '⟦',
    'LeftDownTeeVector;': '⥡',
    'LeftDownVector;': '⇃',
    'LeftDownVectorBar;': '⥙',
    'LeftFloor;': '⌊',
    'LeftRightArrow;': '↔',
    'LeftRightVector;': '⥎',
    'LeftTee;': '⊣',
    'LeftTeeArrow;': '↤',
    'LeftTeeVector;': '⥚',
    'LeftTriangle;': '⊲',
    'LeftTriangleBar;': '⧏',
    'LeftTriangleEqual;': '⊴',
    'LeftUpDownVector;': '⥑',
    'LeftUpTeeVector;': '⥠',
    'LeftUpVector;': '↿',
    'LeftUpVectorBar;': '⥘',
    'LeftVector;': '↼',
    'LeftVectorBar;': '⥒',
    'Leftarrow;': '⇐',
    'Leftrightarrow;': '⇔',
    'LessEqualGreater;': '⋚',
    'LessFullEqual;': '≦',
    'LessGreater;': '≶',
    'LessLess;': '⪡',
    'LessSlantEqual;': '⩽',
    'LessTilde;': '≲',
    'Lfr;': '𝔏',
    'Ll;': '⋘',
    'Lleftarrow;': '⇚',
    'Lmidot;': 'Ŀ',
    'LongLeftArrow;': '⟵',
    'LongLeftRightArrow;': '⟷',
    'LongRightArrow;': '⟶',
    'Longleftarrow;': '⟸',
    'Longleftrightarrow;': '⟺',
    'Longrightarrow;': '⟹',
    'Lopf;': '𝕃',
    'LowerLeftArrow;': '↙',
    'LowerRightArrow;': '↘',
    'Lscr;': 'ℒ',
    'Lsh;': '↰',
    'Lstrok;': 'Ł',
    'Lt;': '≪',
    'Map;': '⤅',
    'Mcy;': 'М',
    'MediumSpace;': '\u205f',
    'Mellintrf;': 'ℳ',
    'Mfr;': '𝔐',
    'MinusPlus;': '∓',
    'Mopf;': '𝕄',
    'Mscr;': 'ℳ',
    'Mu;': 'Μ',
    'NJcy;': 'Њ',
    'Nacute;': 'Ń',
    'Ncaron;': 'Ň',
    'Ncedil;': 'Ņ',
    'Ncy;': 'Н',
    'NegativeMediumSpace;': '\u200b',
    'NegativeThickSpace;': '\u200b',
    'NegativeThinSpace;': '\u200b',
    'NegativeVeryThinSpace;': '\u200b',
    'NestedGreaterGreater;': '≫',
    'NestedLessLess;': '≪',
    'NewLine;': '\n',
    'Nfr;': '𝔑',
    'NoBreak;': '\u2060',
    'NonBreakingSpace;': '\xa0',
    'Nopf;': 'ℕ',
    'Not;': '⫬',
    'NotCongruent;': '≢',
    'NotCupCap;': '≭',
    'NotDoubleVerticalBar;': '∦',
    'NotElement;': '∉',
    'NotEqual;': '≠',
    'NotEqualTilde;': '≂̸',
    'NotExists;': '∄',
    'NotGreater;': '≯',
    'NotGreaterEqual;': '≱',
    'NotGreaterFullEqual;': '≧̸',
    'NotGreaterGreater;': '≫̸',
    'NotGreaterLess;': '≹',
    'NotGreaterSlantEqual;': '⩾̸',
    'NotGreaterTilde;': '≵',
    'NotHumpDownHump;': '≎̸',
    'NotHumpEqual;': '≏̸',
    'NotLeftTriangle;': '⋪',
    'NotLeftTriangleBar;': '⧏̸',
    'NotLeftTriangleEqual;': '⋬',
    'NotLess;': '≮',
    'NotLessEqual;': '≰',
    'NotLessGreater;': '≸',
    'NotLessLess;': '≪̸',
    'NotLessSlantEqual;': '⩽̸',
    'NotLessTilde;': '≴',
    'NotNestedGreaterGreater;': '⪢̸',
    'NotNestedLessLess;': '⪡̸',
    'NotPrecedes;': '⊀',
    'NotPrecedesEqual;': '⪯̸',
    'NotPrecedesSlantEqual;': '⋠',
    'NotReverseElement;': '∌',
    'NotRightTriangle;': '⋫',
    'NotRightTriangleBar;': '⧐̸',
    'NotRightTriangleEqual;': '⋭',
    'NotSquareSubset;': '⊏̸',
    'NotSquareSubsetEqual;': '⋢',
    'NotSquareSuperset;': '⊐̸',
    'NotSquareSupersetEqual;': '⋣',
    'NotSubset;': '⊂⃒',
    'NotSubsetEqual;': '⊈',
    'NotSucceeds;': '⊁',
    'NotSucceedsEqual;': '⪰̸',
    'NotSucceedsSlantEqual;': '⋡',
    'NotSucceedsTilde;': '≿̸',
    'NotSuperset;': '⊃⃒',
    'NotSupersetEqual;': '⊉',
    'NotTilde;': '≁',
    'NotTildeEqual;': '≄',
    'NotTildeFullEqual;': '≇',
    'NotTildeTilde;': '≉',
    'NotVerticalBar;': '∤',
    'Nscr;': '𝒩',
    'Ntilde': 'Ñ',
    'Ntilde;': 'Ñ',
    'Nu;': 'Ν',
    'OElig;': 'Œ',
    'Oacute': 'Ó',
    'Oacute;': 'Ó',
    'Ocirc': 'Ô',
    'Ocirc;': 'Ô',
    'Ocy;': 'О',
    'Odblac;': 'Ő',
    'Ofr;': '𝔒',
    'Ograve': 'Ò',
    'Ograve;': 'Ò',
    'Omacr;': 'Ō',
    'Omega;': 'Ω',
    'Omicron;': 'Ο',
    'Oopf;': '𝕆',
    'OpenCurlyDoubleQuote;': '“',
    'OpenCurlyQuote;': '‘',
    'Or;': '⩔',
    'Oscr;': '𝒪',
    'Oslash': 'Ø',
    'Oslash;': 'Ø',
    'Otilde': 'Õ',
    'Otilde;': 'Õ',
    'Otimes;': '⨷',
    'Ouml': 'Ö',
    'Ouml;': 'Ö',
    'OverBar;': '‾',
    'OverBrace;': '⏞',
    'OverBracket;': '⎴',
    'OverParenthesis;': '⏜',
    'PartialD;': '∂',
    'Pcy;': 'П',
    'Pfr;': '𝔓',
    'Phi;': 'Φ',
    'Pi;': 'Π',
    'PlusMinus;': '±',
    'Poincareplane;': 'ℌ',
    'Popf;': 'ℙ',
    'Pr;': '⪻',
    'Precedes;': '≺',
    'PrecedesEqual;': '⪯',
    'PrecedesSlantEqual;': '≼',
    'PrecedesTilde;': '≾',
    'Prime;': '″',
    'Product;': '∏',
    'Proportion;': '∷',
    'Proportional;': '∝',
    'Pscr;': '𝒫',
    'Psi;': 'Ψ',
    'QUOT': '"',
    'QUOT;': '"',
    'Qfr;': '𝔔',
    'Qopf;': 'ℚ',
    'Qscr;': '𝒬',
    'RBarr;': '⤐',
    'REG': '®',
    'REG;': '®',
    'Racute;': 'Ŕ',
    'Rang;': '⟫',
    'Rarr;': '↠',
    'Rarrtl;': '⤖',
    'Rcaron;': 'Ř',
    'Rcedil;': 'Ŗ',
    'Rcy;': 'Р',
    'Re;': 'ℜ',
    'ReverseElement;': '∋',
    'ReverseEquilibrium;': '⇋',
    'ReverseUpEquilibrium;': '⥯',
    'Rfr;': 'ℜ',
    'Rho;': 'Ρ',
    'RightAngleBracket;': '⟩',
    'RightArrow;': '→',
    'RightArrowBar;': '⇥',
    'RightArrowLeftArrow;': '⇄',
    'RightCeiling;': '⌉',
    'RightDoubleBracket;': '⟧',
    'RightDownTeeVector;': '⥝',
    'RightDownVector;': '⇂',
    'RightDownVectorBar;': '⥕',
    'RightFloor;': '⌋',
    'RightTee;': '⊢',
    'RightTeeArrow;': '↦',
    'RightTeeVector;': '⥛',
    'RightTriangle;': '⊳',
    'RightTriangleBar;': '⧐',
    'RightTriangleEqual;': '⊵',
    'RightUpDownVector;': '⥏',
    'RightUpTeeVector;': '⥜',
    'RightUpVector;': '↾',
    'RightUpVectorBar;': '⥔',
    'RightVector;': '⇀',
    'RightVectorBar;': '⥓',
    'Rightarrow;': '⇒',
    'Ropf;': 'ℝ',
    'RoundImplies;': '⥰',
    'Rrightarrow;': '⇛',
    'Rscr;': 'ℛ',
    'Rsh;': '↱',
    'RuleDelayed;': '⧴',
    'SHCHcy;': 'Щ',
    'SHcy;': 'Ш',
    'SOFTcy;': 'Ь',
    'Sacute;': 'Ś',
    'Sc;': '⪼',
    'Scaron;': 'Š',
    'Scedil;': 'Ş',
    'Scirc;': 'Ŝ',
    'Scy;': 'С',
    'Sfr;': '𝔖',
    'ShortDownArrow;': '↓',
    'ShortLeftArrow;': '←',
    'ShortRightArrow;': '→',
    'ShortUpArrow;': '↑',
    'Sigma;': 'Σ',
    'SmallCircle;': '∘',
    'Sopf;': '𝕊',
    'Sqrt;': '√',
    'Square;': '□',
    'SquareIntersection;': '⊓',
    'SquareSubset;': '⊏',
    'SquareSubsetEqual;': '⊑',
    'SquareSuperset;': '⊐',
    'SquareSupersetEqual;': '⊒',
    'SquareUnion;': '⊔',
    'Sscr;': '𝒮',
    'Star;': '⋆',
    'Sub;': '⋐',
    'Subset;': '⋐',
    'SubsetEqual;': '⊆',
    'Succeeds;': '≻',
    'SucceedsEqual;': '⪰',
    'SucceedsSlantEqual;': '≽',
    'SucceedsTilde;': '≿',
    'SuchThat;': '∋',
    'Sum;': '∑',
    'Sup;': '⋑',
    'Superset;': '⊃',
    'SupersetEqual;': '⊇',
    'Supset;': '⋑',
    'THORN': 'Þ',
    'THORN;': 'Þ',
    'TRADE;': '™',
    'TSHcy;': 'Ћ',
    'TScy;': 'Ц',
    'Tab;': '\t',
    'Tau;': 'Τ',
    'Tcaron;': 'Ť',
    'Tcedil;': 'Ţ',
    'Tcy;': 'Т',
    'Tfr;': '𝔗',
    'Therefore;': '∴',
    'Theta;': 'Θ',
    'ThickSpace;': '\u205f\u200a',
    'ThinSpace;': '\u2009',
    'Tilde;': '∼',
    'TildeEqual;': '≃',
    'TildeFullEqual;': '≅',
    'TildeTilde;': '≈',
    'Topf;': '𝕋',
    'TripleDot;': '⃛',
    'Tscr;': '𝒯',
    'Tstrok;': 'Ŧ',
    'Uacute': 'Ú',
    'Uacute;': 'Ú',
    'Uarr;': '↟',
    'Uarrocir;': '⥉',
    'Ubrcy;': 'Ў',
    'Ubreve;': 'Ŭ',
    'Ucirc': 'Û',
    'Ucirc;': 'Û',
    'Ucy;': 'У',
    'Udblac;': 'Ű',
    'Ufr;': '𝔘',
    'Ugrave': 'Ù',
    'Ugrave;': 'Ù',
    'Umacr;': 'Ū',
    'UnderBar;': '_',
    'UnderBrace;': '⏟',
    'UnderBracket;': '⎵',
    'UnderParenthesis;': '⏝',
    'Union;': '⋃',
    'UnionPlus;': '⊎',
    'Uogon;': 'Ų',
    'Uopf;': '𝕌',
    'UpArrow;': '↑',
    'UpArrowBar;': '⤒',
    'UpArrowDownArrow;': '⇅',
    'UpDownArrow;': '↕',
    'UpEquilibrium;': '⥮',
    'UpTee;': '⊥',
    'UpTeeArrow;': '↥',
    'Uparrow;': '⇑',
    'Updownarrow;': '⇕',
    'UpperLeftArrow;': '↖',
    'UpperRightArrow;': '↗',
    'Upsi;': 'ϒ',
    'Upsilon;': 'Υ',
    'Uring;': 'Ů',
    'Uscr;': '𝒰',
    'Utilde;': 'Ũ',
    'Uuml': 'Ü',
    'Uuml;': 'Ü',
    'VDash;': '⊫',
    'Vbar;': '⫫',
    'Vcy;': 'В',
    'Vdash;': '⊩',
    'Vdashl;': '⫦',
    'Vee;': '⋁',
    'Verbar;': '‖',
    'Vert;': '‖',
    'VerticalBar;': '∣',
    'VerticalLine;': '|',
    'VerticalSeparator;': '❘',
    'VerticalTilde;': '≀',
    'VeryThinSpace;': '\u200a',
    'Vfr;': '𝔙',
    'Vopf;': '𝕍',
    'Vscr;': '𝒱',
    'Vvdash;': '⊪',
    'Wcirc;': 'Ŵ',
    'Wedge;': '⋀',
    'Wfr;': '𝔚',
    'Wopf;': '𝕎',
    'Wscr;': '𝒲',
    'Xfr;': '𝔛',
    'Xi;': 'Ξ',
    'Xopf;': '𝕏',
    'Xscr;': '𝒳',
    'YAcy;': 'Я',
    'YIcy;': 'Ї',
    'YUcy;': 'Ю',
    'Yacute': 'Ý',
    'Yacute;': 'Ý',
    'Ycirc;': 'Ŷ',
    'Ycy;': 'Ы',
    'Yfr;': '𝔜',
    'Yopf;': '𝕐',
    'Yscr;': '𝒴',
    'Yuml;': 'Ÿ',
    'ZHcy;': 'Ж',
    'Zacute;': 'Ź',
    'Zcaron;': 'Ž',
    'Zcy;': 'З',
    'Zdot;': 'Ż',
    'ZeroWidthSpace;': '\u200b',
    'Zeta;': 'Ζ',
    'Zfr;': 'ℨ',
    'Zopf;': 'ℤ',
    'Zscr;': '𝒵',
    'aacute': 'á',
    'aacute;': 'á',
    'abreve;': 'ă',
    'ac;': '∾',
    'acE;': '∾̳',
    'acd;': '∿',
    'acirc': 'â',
    'acirc;': 'â',
    'acute': '´',
    'acute;': '´',
    'acy;': 'а',
    'aelig': 'æ',
    'aelig;': 'æ',
    'af;': '\u2061',
    'afr;': '𝔞',
    'agrave': 'à',
    'agrave;': 'à',
    'alefsym;': 'ℵ',
    'aleph;': 'ℵ',
    'alpha;': 'α',
    'amacr;': 'ā',
    'amalg;': '⨿',
    'amp': '&',
    'amp;': '&',
    'and;': '∧',
    'andand;': '⩕',
    'andd;': '⩜',
    'andslope;': '⩘',
    'andv;': '⩚',
    'ang;': '∠',
    'ange;': '⦤',
    'angle;': '∠',
    'angmsd;': '∡',
    'angmsdaa;': '⦨',
    'angmsdab;': '⦩',
    'angmsdac;': '⦪',
    'angmsdad;': '⦫',
    'angmsdae;': '⦬',
    'angmsdaf;': '⦭',
    'angmsdag;': '⦮',
    'angmsdah;': '⦯',
    'angrt;': '∟',
    'angrtvb;': '⊾',
    'angrtvbd;': '⦝',
    'angsph;': '∢',
    'angst;': 'Å',
    'angzarr;': '⍼',
    'aogon;': 'ą',
    'aopf;': '𝕒',
    'ap;': '≈',
    'apE;': '⩰',
    'apacir;': '⩯',
    'ape;': '≊',
    'apid;': '≋',
    'apos;': "'",
    'approx;': '≈',
    'approxeq;': '≊',
    'aring': 'å',
    'aring;': 'å',
    'ascr;': '𝒶',
    'ast;': '*',
    'asymp;': '≈',
    'asympeq;': '≍',
    'atilde': 'ã',
    'atilde;': 'ã',
    'auml': 'ä',
    'auml;': 'ä',
    'awconint;': '∳',
    'awint;': '⨑',
    'bNot;': '⫭',
    'backcong;': '≌',
    'backepsilon;': '϶',
    'backprime;': '‵',
    'backsim;': '∽',
    'backsimeq;': '⋍',
    'barvee;': '⊽',
    'barwed;': '⌅',
    'barwedge;': '⌅',
    'bbrk;': '⎵',
    'bbrktbrk;': '⎶',
    'bcong;': '≌',
    'bcy;': 'б',
    'bdquo;': '„',
    'becaus;': '∵',
    'because;': '∵',
    'bemptyv;': '⦰',
    'bepsi;': '϶',
    'bernou;': 'ℬ',
    'beta;': 'β',
    'beth;': 'ℶ',
    'between;': '≬',
    'bfr;': '𝔟',
    'bigcap;': '⋂',
    'bigcirc;': '◯',
    'bigcup;': '⋃',
    'bigodot;': '⨀',
    'bigoplus;': '⨁',
    'bigotimes;': '⨂',
    'bigsqcup;': '⨆',
    'bigstar;': '★',
    'bigtriangledown;': '▽',
    'bigtriangleup;': '△',
    'biguplus;': '⨄',
    'bigvee;': '⋁',
    'bigwedge;': '⋀',
    'bkarow;': '⤍',
    'blacklozenge;': '⧫',
    'blacksquare;': '▪',
    'blacktriangle;': '▴',
    'blacktriangledown;': '▾',
    'blacktriangleleft;': '◂',
    'blacktriangleright;': '▸',
    'blank;': '␣',
    'blk12;': '▒',
    'blk14;': '░',
    'blk34;': '▓',
    'block;': '█',
    'bne;': '=⃥',
    'bnequiv;': '≡⃥',
    'bnot;': '⌐',
    'bopf;': '𝕓',
    'bot;': '⊥',
    'bottom;': '⊥',
    'bowtie;': '⋈',
    'boxDL;': '╗',
    'boxDR;': '╔',
    'boxDl;': '╖',
    'boxDr;': '╓',
    'boxH;': '═',
    'boxHD;': '╦',
    'boxHU;': '╩',
    'boxHd;': '╤',
    'boxHu;': '╧',
    'boxUL;': '╝',
    'boxUR;': '╚',
    'boxUl;': '╜',
    'boxUr;': '╙',
    'boxV;': '║',
    'boxVH;': '╬',
    'boxVL;': '╣',
    'boxVR;': '╠',
    'boxVh;': '╫',
    'boxVl;': '╢',
    'boxVr;': '╟',
    'boxbox;': '⧉',
    'boxdL;': '╕',
    'boxdR;': '╒',
    'boxdl;': '┐',
    'boxdr;': '┌',
    'boxh;': '─',
    'boxhD;': '╥',
    'boxhU;': '╨',
    'boxhd;': '┬',
    'boxhu;': '┴',
    'boxminus;': '⊟',
    'boxplus;': '⊞',
    'boxtimes;': '⊠',
    'boxuL;': '╛',
    'boxuR;': '╘',
    'boxul;': '┘',
    'boxur;': '└',
    'boxv;': '│',
    'boxvH;': '╪',
    'boxvL;': '╡',
    'boxvR;': '╞',
    'boxvh;': '┼',
    'boxvl;': '┤',
    'boxvr;': '├',
    'bprime;': '‵',
    'breve;': '˘',
    'brvbar': '¦',
    'brvbar;': '¦',
    'bscr;': '𝒷',
    'bsemi;': '⁏',
    'bsim;': '∽',
    'bsime;': '⋍',
    'bsol;': '\\',
    'bsolb;': '⧅',
    'bsolhsub;': '⟈',
    'bull;': '•',
    'bullet;': '•',
    'bump;': '≎',
    'bumpE;': '⪮',
    'bumpe;': '≏',
    'bumpeq;': '≏',
    'cacute;': 'ć',
    'cap;': '∩',
    'capand;': '⩄',
    'capbrcup;': '⩉',
    'capcap;': '⩋',
    'capcup;': '⩇',
    'capdot;': '⩀',
    'caps;': '∩︀',
    'caret;': '⁁',
    'caron;': 'ˇ',
    'ccaps;': '⩍',
    'ccaron;': 'č',
    'ccedil': 'ç',
    'ccedil;': 'ç',
    'ccirc;': 'ĉ',
    'ccups;': '⩌',
    'ccupssm;': '⩐',
    'cdot;': 'ċ',
    'cedil': '¸',
    'cedil;': '¸',
    'cemptyv;': '⦲',
    'cent': '¢',
    'cent;': '¢',
    'centerdot;': '·',
    'cfr;': '𝔠',
    'chcy;': 'ч',
    'check;': '✓',
    'checkmark;': '✓',
    'chi;': 'χ',
    'cir;': '○',
    'cirE;': '⧃',
    'circ;': 'ˆ',
    'circeq;': '≗',
    'circlearrowleft;': '↺',
    'circlearrowright;': '↻',
    'circledR;': '®',
    'circledS;': 'Ⓢ',
    'circledast;': '⊛',
    'circledcirc;': '⊚',
    'circleddash;': '⊝',
    'cire;': '≗',
    'cirfnint;': '⨐',
    'cirmid;': '⫯',
    'cirscir;': '⧂',
    'clubs;': '♣',
    'clubsuit;': '♣',
    'colon;': ':',
    'colone;': '≔',
    'coloneq;': '≔',
    'comma;': ',',
    'commat;': '@',
    'comp;': '∁',
    'compfn;': '∘',
    'complement;': '∁',
    'complexes;': 'ℂ',
    'cong;': '≅',
    'congdot;': '⩭',
    'conint;': '∮',
    'copf;': '𝕔',
    'coprod;': '∐',
    'copy': '©',
    'copy;': '©',
    'copysr;': '℗',
    'crarr;': '↵',
    'cross;': '✗',
    'cscr;': '𝒸',
    'csub;': '⫏',
    'csube;': '⫑',
    'csup;': '⫐',
    'csupe;': '⫒',
    'ctdot;': '⋯',
    'cudarrl;': '⤸',
    'cudarrr;': '⤵',
    'cuepr;': '⋞',
    'cuesc;': '⋟',
    'cularr;': '↶',
    'cularrp;': '⤽',
    'cup;': '∪',
    'cupbrcap;': '⩈',
    'cupcap;': '⩆',
    'cupcup;': '⩊',
    'cupdot;': '⊍',
    'cupor;': '⩅',
    'cups;': '∪︀',
    'curarr;': '↷',
    'curarrm;': '⤼',
    'curlyeqprec;': '⋞',
    'curlyeqsucc;': '⋟',
    'curlyvee;': '⋎',
    'curlywedge;': '⋏',
    'curren': '¤',
    'curren;': '¤',
    'curvearrowleft;': '↶',
    'curvearrowright;': '↷',
    'cuvee;': '⋎',
    'cuwed;': '⋏',
    'cwconint;': '∲',
    'cwint;': '∱',
    'cylcty;': '⌭',
    'dArr;': '⇓',
    'dHar;': '⥥',
    'dagger;': '†',
    'daleth;': 'ℸ',
    'darr;': '↓',
    'dash;': '‐',
    'dashv;': '⊣',
    'dbkarow;': '⤏',
    'dblac;': '˝',
    'dcaron;': 'ď',
    'dcy;': 'д',
    'dd;': 'ⅆ',
    'ddagger;': '‡',
    'ddarr;': '⇊',
    'ddotseq;': '⩷',
    'deg': '°',
    'deg;': '°',
    'delta;': 'δ',
    'demptyv;': '⦱',
    'dfisht;': '⥿',
    'dfr;': '𝔡',
    'dharl;': '⇃',
    'dharr;': '⇂',
    'diam;': '⋄',
    'diamond;': '⋄',
    'diamondsuit;': '♦',
    'diams;': '♦',
    'die;': '¨',
    'digamma;': 'ϝ',
    'disin;': '⋲',
    'div;': '÷',
    'divide': '÷',
    'divide;': '÷',
    'divideontimes;': '⋇',
    'divonx;': '⋇',
    'djcy;': 'ђ',
    'dlcorn;': '⌞',
    'dlcrop;': '⌍',
    'dollar;': '$',
    'dopf;': '𝕕',
    'dot;': '˙',
    'doteq;': '≐',
    'doteqdot;': '≑',
    'dotminus;': '∸',
    'dotplus;': '∔',
    'dotsquare;': '⊡',
    'doublebarwedge;': '⌆',
    'downarrow;': '↓',
    'downdownarrows;': '⇊',
    'downharpoonleft;': '⇃',
    'downharpoonright;': '⇂',
    'drbkarow;': '⤐',
    'drcorn;': '⌟',
    'drcrop;': '⌌',
    'dscr;': '𝒹',
    'dscy;': 'ѕ',
    'dsol;': '⧶',
    'dstrok;': 'đ',
    'dtdot;': '⋱',
    'dtri;': '▿',
    'dtrif;': '▾',
    'duarr;': '⇵',
    'duhar;': '⥯',
    'dwangle;': '⦦',
    'dzcy;': 'џ',
    'dzigrarr;': '⟿',
    'eDDot;': '⩷',
    'eDot;': '≑',
    'eacute': 'é',
    'eacute;': 'é',
    'easter;': '⩮',
    'ecaron;': 'ě',
    'ecir;': '≖',
    'ecirc': 'ê',
    'ecirc;': 'ê',
    'ecolon;': '≕',
    'ecy;': 'э',
    'edot;': 'ė',
    'ee;': 'ⅇ',
    'efDot;': '≒',
    'efr;': '𝔢',
    'eg;': '⪚',
    'egrave': 'è',
    'egrave;': 'è',
    'egs;': '⪖',
    'egsdot;': '⪘',
    'el;': '⪙',
    'elinters;': '⏧',
    'ell;': 'ℓ',
    'els;': '⪕',
    'elsdot;': '⪗',
    'emacr;': 'ē',
    'empty;': '∅',
    'emptyset;': '∅',
    'emptyv;': '∅',
    'emsp13;': '\u2004',
    'emsp14;': '\u2005',
    'emsp;': '\u2003',
    'eng;': 'ŋ',
    'ensp;': '\u2002',
    'eogon;': 'ę',
    'eopf;': '𝕖',
    'epar;': '⋕',
    'eparsl;': '⧣',
    'eplus;': '⩱',
    'epsi;': 'ε',
    'epsilon;': 'ε',
    'epsiv;': 'ϵ',
    'eqcirc;': '≖',
    'eqcolon;': '≕',
    'eqsim;': '≂',
    'eqslantgtr;': '⪖',
    'eqslantless;': '⪕',
    'equals;': '=',
    'equest;': '≟',
    'equiv;': '≡',
    'equivDD;': '⩸',
    'eqvparsl;': '⧥',
    'erDot;': '≓',
    'erarr;': '⥱',
    'escr;': 'ℯ',
    'esdot;': '≐',
    'esim;': '≂',
    'eta;': 'η',
    'eth': 'ð',
    'eth;': 'ð',
    'euml': 'ë',
    'euml;': 'ë',
    'euro;': '€',
    'excl;': '!',
    'exist;': '∃',
    'expectation;': 'ℰ',
    'exponentiale;': 'ⅇ',
    'fallingdotseq;': '≒',
    'fcy;': 'ф',
    'female;': '♀',
    'ffilig;': 'ﬃ',
    'fflig;': 'ﬀ',
    'ffllig;': 'ﬄ',
    'ffr;': '𝔣',
    'filig;': 'ﬁ',
    'fjlig;': 'fj',
    'flat;': '♭',
    'fllig;': 'ﬂ',
    'fltns;': '▱',
    'fnof;': 'ƒ',
    'fopf;': '𝕗',
    'forall;': '∀',
    'fork;': '⋔',
    'forkv;': '⫙',
    'fpartint;': '⨍',
    'frac12': '½',
    'frac12;': '½',
    'frac13;': '⅓',
    'frac14': '¼',
    'frac14;': '¼',
    'frac15;': '⅕',
    'frac16;': '⅙',
    'frac18;': '⅛',
    'frac23;': '⅔',
    'frac25;': '⅖',
    'frac34': '¾',
    'frac34;': '¾',
    'frac35;': '⅗',
    'frac38;': '⅜',
    'frac45;': '⅘',
    'frac56;': '⅚',
    'frac58;': '⅝',
    'frac78;': '⅞',
    'frasl;': '⁄',
    'frown;': '⌢',
    'fscr;': '𝒻',
    'gE;': '≧',
    'gEl;': '⪌',
    'gacute;': 'ǵ',
    'gamma;': 'γ',
    'gammad;': 'ϝ',
    'gap;': '⪆',
    'gbreve;': 'ğ',
    'gcirc;': 'ĝ',
    'gcy;': 'г',
    'gdot;': 'ġ',
    'ge;': '≥',
    'gel;': '⋛',
    'geq;': '≥',
    'geqq;': '≧',
    'geqslant;': '⩾',
    'ges;': '⩾',
    'gescc;': '⪩',
    'gesdot;': '⪀',
    'gesdoto;': '⪂',
    'gesdotol;': '⪄',
    'gesl;': '⋛︀',
    'gesles;': '⪔',
    'gfr;': '𝔤',
    'gg;': '≫',
    'ggg;': '⋙',
    'gimel;': 'ℷ',
    'gjcy;': 'ѓ',
    'gl;': '≷',
    'glE;': '⪒',
    'gla;': '⪥',
    'glj;': '⪤',
    'gnE;': '≩',
    'gnap;': '⪊',
    'gnapprox;': '⪊',
    'gne;': '⪈',
    'gneq;': '⪈',
    'gneqq;': '≩',
    'gnsim;': '⋧',
    'gopf;': '𝕘',
    'grave;': '`',
    'gscr;': 'ℊ',
    'gsim;': '≳',
    'gsime;': '⪎',
    'gsiml;': '⪐',
    'gt': '>',
    'gt;': '>',
    'gtcc;': '⪧',
    'gtcir;': '⩺',
    'gtdot;': '⋗',
    'gtlPar;': '⦕',
    'gtquest;': '⩼',
    'gtrapprox;': '⪆',
    'gtrarr;': '⥸',
    'gtrdot;': '⋗',
    'gtreqless;': '⋛',
    'gtreqqless;': '⪌',
    'gtrless;': '≷',
    'gtrsim;': '≳',
    'gvertneqq;': '≩︀',
    'gvnE;': '≩︀',
    'hArr;': '⇔',
    'hairsp;': '\u200a',
    'half;': '½',
    'hamilt;': 'ℋ',
    'hardcy;': 'ъ',
    'harr;': '↔',
    'harrcir;': '⥈',
    'harrw;': '↭',
    'hbar;': 'ℏ',
    'hcirc;': 'ĥ',
    'hearts;': '♥',
    'heartsuit;': '♥',
    'hellip;': '…',
    'hercon;': '⊹',
    'hfr;': '𝔥',
    'hksearow;': '⤥',
    'hkswarow;': '⤦',
    'hoarr;': '⇿',
    'homtht;': '∻',
    'hookleftarrow;': '↩',
    'hookrightarrow;': '↪',
    'hopf;': '𝕙',
    'horbar;': '―',
    'hscr;': '𝒽',
    'hslash;': 'ℏ',
    'hstrok;': 'ħ',
    'hybull;': '⁃',
    'hyphen;': '‐',
    'iacute': 'í',
    'iacute;': 'í',
    'ic;': '\u2063',
    'icirc': 'î',
    'icirc;': 'î',
    'icy;': 'и',
    'iecy;': 'е',
    'iexcl': '¡',
    'iexcl;': '¡',
    'iff;': '⇔',
    'ifr;': '𝔦',
    'igrave': 'ì',
    'igrave;': 'ì',
    'ii;': 'ⅈ',
    'iiiint;': '⨌',
    'iiint;': '∭',
    'iinfin;': '⧜',
    'iiota;': '℩',
    'ijlig;': 'ĳ',
    'imacr;': 'ī',
    'image;': 'ℑ',
    'imagline;': 'ℐ',
    'imagpart;': 'ℑ',
    'imath;': 'ı',
    'imof;': '⊷',
    'imped;': 'Ƶ',
    'in;': '∈',
    'incare;': '℅',
    'infin;': '∞',
    'infintie;': '⧝',
    'inodot;': 'ı',
    'int;': '∫',
    'intcal;': '⊺',
    'integers;': 'ℤ',
    'intercal;': '⊺',
    'intlarhk;': '⨗',
    'intprod;': '⨼',
    'iocy;': 'ё',
    'iogon;': 'į',
    'iopf;': '𝕚',
    'iota;': 'ι',
    'iprod;': '⨼',
    'iquest': '¿',
    'iquest;': '¿',
    'iscr;': '𝒾',
    'isin;': '∈',
    'isinE;': '⋹',
    'isindot;': '⋵',
    'isins;': '⋴',
    'isinsv;': '⋳',
    'isinv;': '∈',
    'it;': '\u2062',
    'itilde;': 'ĩ',
    'iukcy;': 'і',
    'iuml': 'ï',
    'iuml;': 'ï',
    'jcirc;': 'ĵ',
    'jcy;': 'й',
    'jfr;': '𝔧',
    'jmath;': 'ȷ',
    'jopf;': '𝕛',
    'jscr;': '𝒿',
    'jsercy;': 'ј',
    'jukcy;': 'є',
    'kappa;': 'κ',
    'kappav;': 'ϰ',
    'kcedil;': 'ķ',
    'kcy;': 'к',
    'kfr;': '𝔨',
    'kgreen;': 'ĸ',
    'khcy;': 'х',
    'kjcy;': 'ќ',
    'kopf;': '𝕜',
    'kscr;': '𝓀',
    'lAarr;': '⇚',
    'lArr;': '⇐',
    'lAtail;': '⤛',
    'lBarr;': '⤎',
    'lE;': '≦',
    'lEg;': '⪋',
    'lHar;': '⥢',
    'lacute;': 'ĺ',
    'laemptyv;': '⦴',
    'lagran;': 'ℒ',
    'lambda;': 'λ',
    'lang;': '⟨',
    'langd;': '⦑',
    'langle;': '⟨',
    'lap;': '⪅',
    'laquo': '«',
    'laquo;': '«',
    'larr;': '←',
    'larrb;': '⇤',
    'larrbfs;': '⤟',
    'larrfs;': '⤝',
    'larrhk;': '↩',
    'larrlp;': '↫',
    'larrpl;': '⤹',
    'larrsim;': '⥳',
    'larrtl;': '↢',
    'lat;': '⪫',
    'latail;': '⤙',
    'late;': '⪭',
    'lates;': '⪭︀',
    'lbarr;': '⤌',
    'lbbrk;': '❲',
    'lbrace;': '{',
    'lbrack;': '[',
    'lbrke;': '⦋',
    'lbrksld;': '⦏',
    'lbrkslu;': '⦍',
    'lcaron;': 'ľ',
    'lcedil;': 'ļ',
    'lceil;': '⌈',
    'lcub;': '{',
    'lcy;': 'л',
    'ldca;': '⤶',
    'ldquo;': '“',
    'ldquor;': '„',
    'ldrdhar;': '⥧',
    'ldrushar;': '⥋',
    'ldsh;': '↲',
    'le;': '≤',
    'leftarrow;': '←',
    'leftarrowtail;': '↢',
    'leftharpoondown;': '↽',
    'leftharpoonup;': '↼',
    'leftleftarrows;': '⇇',
    'leftrightarrow;': '↔',
    'leftrightarrows;': '⇆',
    'leftrightharpoons;': '⇋',
    'leftrightsquigarrow;': '↭',
    'leftthreetimes;': '⋋',
    'leg;': '⋚',
    'leq;': '≤',
    'leqq;': '≦',
    'leqslant;': '⩽',
    'les;': '⩽',
    'lescc;': '⪨',
    'lesdot;': '⩿',
    'lesdoto;': '⪁',
    'lesdotor;': '⪃',
    'lesg;': '⋚︀',
    'lesges;': '⪓',
    'lessapprox;': '⪅',
    'lessdot;': '⋖',
    'lesseqgtr;': '⋚',
    'lesseqqgtr;': '⪋',
    'lessgtr;': '≶',
    'lesssim;': '≲',
    'lfisht;': '⥼',
    'lfloor;': '⌊',
    'lfr;': '𝔩',
    'lg;': '≶',
    'lgE;': '⪑',
    'lhard;': '↽',
    'lharu;': '↼',
    'lharul;': '⥪',
    'lhblk;': '▄',
    'ljcy;': 'љ',
    'll;': '≪',
    'llarr;': '⇇',
    'llcorner;': '⌞',
    'llhard;': '⥫',
    'lltri;': '◺',
    'lmidot;': 'ŀ',
    'lmoust;': '⎰',
    'lmoustache;': '⎰',
    'lnE;': '≨',
    'lnap;': '⪉',
    'lnapprox;': '⪉',
    'lne;': '⪇',
    'lneq;': '⪇',
    'lneqq;': '≨',
    'lnsim;': '⋦',
    'loang;': '⟬',
    'loarr;': '⇽',
    'lobrk;': '⟦',
    'longleftarrow;': '⟵',
    'longleftrightarrow;': '⟷',
    'longmapsto;': '⟼',
    'longrightarrow;': '⟶',
    'looparrowleft;': '↫',
    'looparrowright;': '↬',
    'lopar;': '⦅',
    'lopf;': '𝕝',
    'loplus;': '⨭',
    'lotimes;': '⨴',
    'lowast;': '∗',
    'lowbar;': '_',
    'loz;': '◊',
    'lozenge;': '◊',
    'lozf;': '⧫',
    'lpar;': '(',
    'lparlt;': '⦓',
    'lrarr;': '⇆',
    'lrcorner;': '⌟',
    'lrhar;': '⇋',
    'lrhard;': '⥭',
    'lrm;': '\u200e',
    'lrtri;': '⊿',
    'lsaquo;': '‹',
    'lscr;': '𝓁',
    'lsh;': '↰',
    'lsim;': '≲',
    'lsime;': '⪍',
    'lsimg;': '⪏',
    'lsqb;': '[',
    'lsquo;': '‘',
    'lsquor;': '‚',
    'lstrok;': 'ł',
    'lt': '<',
    'lt;': '<',
    'ltcc;': '⪦',
    'ltcir;': '⩹',
    'ltdot;': '⋖',
    'lthree;': '⋋',
    'ltimes;': '⋉',
    'ltlarr;': '⥶',
    'ltquest;': '⩻',
    'ltrPar;': '⦖',
    'ltri;': '◃',
    'ltrie;': '⊴',
    'ltrif;': '◂',
    'lurdshar;': '⥊',
    'luruhar;': '⥦',
    'lvertneqq;': '≨︀',
    'lvnE;': '≨︀',
    'mDDot;': '∺',
    'macr': '¯',
    'macr;': '¯',
    'male;': '♂',
    'malt;': '✠',
    'maltese;': '✠',
    'map;': '↦',
    'mapsto;': '↦',
    'mapstodown;': '↧',
    'mapstoleft;': '↤',
    'mapstoup;': '↥',
    'marker;': '▮',
    'mcomma;': '⨩',
    'mcy;': 'м',
    'mdash;': '—',
    'measuredangle;': '∡',
    'mfr;': '𝔪',
    'mho;': '℧',
    'micro': 'µ',
    'micro;': 'µ',
    'mid;': '∣',
    'midast;': '*',
    'midcir;': '⫰',
    'middot': '·',
    'middot;': '·',
    'minus;': '−',
    'minusb;': '⊟',
    'minusd;': '∸',
    'minusdu;': '⨪',
    'mlcp;': '⫛',
    'mldr;': '…',
    'mnplus;': '∓',
    'models;': '⊧',
    'mopf;': '𝕞',
    'mp;': '∓',
    'mscr;': '𝓂',
    'mstpos;': '∾',
    'mu;': 'μ',
    'multimap;': '⊸',
    'mumap;': '⊸',
    'nGg;': '⋙̸',
    'nGt;': '≫⃒',
    'nGtv;': '≫̸',
    'nLeftarrow;': '⇍',
    'nLeftrightarrow;': '⇎',
    'nLl;': '⋘̸',
    'nLt;': '≪⃒',
    'nLtv;': '≪̸',
    'nRightarrow;': '⇏',
    'nVDash;': '⊯',
    'nVdash;': '⊮',
    'nabla;': '∇',
    'nacute;': 'ń',
    'nang;': '∠⃒',
    'nap;': '≉',
    'napE;': '⩰̸',
    'napid;': '≋̸',
    'napos;': 'ŉ',
    'napprox;': '≉',
    'natur;': '♮',
    'natural;': '♮',
    'naturals;': 'ℕ',
    'nbsp': '\xa0',
    'nbsp;': '\xa0',
    'nbump;': '≎̸',
    'nbumpe;': '≏̸',
    'ncap;': '⩃',
    'ncaron;': 'ň',
    'ncedil;': 'ņ',
    'ncong;': '≇',
    'ncongdot;': '⩭̸',
    'ncup;': '⩂',
    'ncy;': 'н',
    'ndash;': '–',
    'ne;': '≠',
    'neArr;': '⇗',
    'nearhk;': '⤤',
    'nearr;': '↗',
    'nearrow;': '↗',
    'nedot;': '≐̸',
    'nequiv;': '≢',
    'nesear;': '⤨',
    'nesim;': '≂̸',
    'nexist;': '∄',
    'nexists;': '∄',
    'nfr;': '𝔫',
    'ngE;': '≧̸',
    'nge;': '≱',
    'ngeq;': '≱',
    'ngeqq;': '≧̸',
    'ngeqslant;': '⩾̸',
    'nges;': '⩾̸',
    'ngsim;': '≵',
    'ngt;': '≯',
    'ngtr;': '≯',
    'nhArr;': '⇎',
    'nharr;': '↮',
    'nhpar;': '⫲',
    'ni;': '∋',
    'nis;': '⋼',
    'nisd;': '⋺',
    'niv;': '∋',
    'njcy;': 'њ',
    'nlArr;': '⇍',
    'nlE;': '≦̸',
    'nlarr;': '↚',
    'nldr;': '‥',
    'nle;': '≰',
    'nleftarrow;': '↚',
    'nleftrightarrow;': '↮',
    'nleq;': '≰',
    'nleqq;': '≦̸',
    'nleqslant;': '⩽̸',
    'nles;': '⩽̸',
    'nless;': '≮',
    'nlsim;': '≴',
    'nlt;': '≮',
    'nltri;': '⋪',
    'nltrie;': '⋬',
    'nmid;': '∤',
    'nopf;': '𝕟',
    'not': '¬',
    'not;': '¬',
    'notin;': '∉',
    'notinE;': '⋹̸',
    'notindot;': '⋵̸',
    'notinva;': '∉',
    'notinvb;': '⋷',
    'notinvc;': '⋶',
    'notni;': '∌',
    'notniva;': '∌',
    'notnivb;': '⋾',
    'notnivc;': '⋽',
    'npar;': '∦',
    'nparallel;': '∦',
    'nparsl;': '⫽⃥',
    'npart;': '∂̸',
    'npolint;': '⨔',
    'npr;': '⊀',
    'nprcue;': '⋠',
    'npre;': '⪯̸',
    'nprec;': '⊀',
    'npreceq;': '⪯̸',
    'nrArr;': '⇏',
    'nrarr;': '↛',
    'nrarrc;': '⤳̸',
    'nrarrw;': '↝̸',
    'nrightarrow;': '↛',
    'nrtri;': '⋫',
    'nrtrie;': '⋭',
    'nsc;': '⊁',
    'nsccue;': '⋡',
    'nsce;': '⪰̸',
    'nscr;': '𝓃',
    'nshortmid;': '∤',
    'nshortparallel;': '∦',
    'nsim;': '≁',
    'nsime;': '≄',
    'nsimeq;': '≄',
    'nsmid;': '∤',
    'nspar;': '∦',
    'nsqsube;': '⋢',
    'nsqsupe;': '⋣',
    'nsub;': '⊄',
    'nsubE;': '⫅̸',
    'nsube;': '⊈',
    'nsubset;': '⊂⃒',
    'nsubseteq;': '⊈',
    'nsubseteqq;': '⫅̸',
    'nsucc;': '⊁',
    'nsucceq;': '⪰̸',
    'nsup;': '⊅',
    'nsupE;': '⫆̸',
    'nsupe;': '⊉',
    'nsupset;': '⊃⃒',
    'nsupseteq;': '⊉',
    'nsupseteqq;': '⫆̸',
    'ntgl;': '≹',
    'ntilde': 'ñ',
    'ntilde;': 'ñ',
    'ntlg;': '≸',
    'ntriangleleft;': '⋪',
    'ntrianglelefteq;': '⋬',
    'ntriangleright;': '⋫',
    'ntrianglerighteq;': '⋭',
    'nu;': 'ν',
    'num;': '#',
    'numero;': '№',
    'numsp;': '\u2007',
    'nvDash;': '⊭',
    'nvHarr;': '⤄',
    'nvap;': '≍⃒',
    'nvdash;': '⊬',
    'nvge;': '≥⃒',
    'nvgt;': '>⃒',
    'nvinfin;': '⧞',
    'nvlArr;': '⤂',
    'nvle;': '≤⃒',
    'nvlt;': '<⃒',
    'nvltrie;': '⊴⃒',
    'nvrArr;': '⤃',
    'nvrtrie;': '⊵⃒',
    'nvsim;': '∼⃒',
    'nwArr;': '⇖',
    'nwarhk;': '⤣',
    'nwarr;': '↖',
    'nwarrow;': '↖',
    'nwnear;': '⤧',
    'oS;': 'Ⓢ',
    'oacute': 'ó',
    'oacute;': 'ó',
    'oast;': '⊛',
    'ocir;': '⊚',
    'ocirc': 'ô',
    'ocirc;': 'ô',
    'ocy;': 'о',
    'odash;': '⊝',
    'odblac;': 'ő',
    'odiv;': '⨸',
    'odot;': '⊙',
    'odsold;': '⦼',
    'oelig;': 'œ',
    'ofcir;': '⦿',
    'ofr;': '𝔬',
    'ogon;': '˛',
    'ograve': 'ò',
    'ograve;': 'ò',
    'ogt;': '⧁',
    'ohbar;': '⦵',
    'ohm;': 'Ω',
    'oint;': '∮',
    'olarr;': '↺',
    'olcir;': '⦾',
    'olcross;': '⦻',
    'oline;': '‾',
    'olt;': '⧀',
    'omacr;': 'ō',
    'omega;': 'ω',
    'omicron;': 'ο',
    'omid;': '⦶',
    'ominus;': '⊖',
    'oopf;': '𝕠',
    'opar;': '⦷',
    'operp;': '⦹',
    'oplus;': '⊕',
    'or;': '∨',
    'orarr;': '↻',
    'ord;': '⩝',
    'order;': 'ℴ',
    'orderof;': 'ℴ',
    'ordf': 'ª',
    'ordf;': 'ª',
    'ordm': 'º',
    'ordm;': 'º',
    'origof;': '⊶',
    'oror;': '⩖',
    'orslope;': '⩗',
    'orv;': '⩛',
    'oscr;': 'ℴ',
    'oslash': 'ø',
    'oslash;': 'ø',
    'osol;': '⊘',
    'otilde': 'õ',
    'otilde;': 'õ',
    'otimes;': '⊗',
    'otimesas;': '⨶',
    'ouml': 'ö',
    'ouml;': 'ö',
    'ovbar;': '⌽',
    'par;': '∥',
    'para': '¶',
    'para;': '¶',
    'parallel;': '∥',
    'parsim;': '⫳',
    'parsl;': '⫽',
    'part;': '∂',
    'pcy;': 'п',
    'percnt;': '%',
    'period;': '.',
    'permil;': '‰',
    'perp;': '⊥',
    'pertenk;': '‱',
    'pfr;': '𝔭',
    'phi;': 'φ',
    'phiv;': 'ϕ',
    'phmmat;': 'ℳ',
    'phone;': '☎',
    'pi;': 'π',
    'pitchfork;': '⋔',
    'piv;': 'ϖ',
    'planck;': 'ℏ',
    'planckh;': 'ℎ',
    'plankv;': 'ℏ',
    'plus;': '+',
    'plusacir;': '⨣',
    'plusb;': '⊞',
    'pluscir;': '⨢',
    'plusdo;': '∔',
    'plusdu;': '⨥',
    'pluse;': '⩲',
    'plusmn': '±',
    'plusmn;': '±',
    'plussim;': '⨦',
    'plustwo;': '⨧',
    'pm;': '±',
    'pointint;': '⨕',
    'popf;': '𝕡',
    'pound': '£',
    'pound;': '£',
    'pr;': '≺',
    'prE;': '⪳',
    'prap;': '⪷',
    'prcue;': '≼',
    'pre;': '⪯',
    'prec;': '≺',
    'precapprox;': '⪷',
    'preccurlyeq;': '≼',
    'preceq;': '⪯',
    'precnapprox;': '⪹',
    'precneqq;': '⪵',
    'precnsim;': '⋨',
    'precsim;': '≾',
    'prime;': '′',
    'primes;': 'ℙ',
    'prnE;': '⪵',
    'prnap;': '⪹',
    'prnsim;': '⋨',
    'prod;': '∏',
    'profalar;': '⌮',
    'profline;': '⌒',
    'profsurf;': '⌓',
    'prop;': '∝',
    'propto;': '∝',
    'prsim;': '≾',
    'prurel;': '⊰',
    'pscr;': '𝓅',
    'psi;': 'ψ',
    'puncsp;': '\u2008',
    'qfr;': '𝔮',
    'qint;': '⨌',
    'qopf;': '𝕢',
    'qprime;': '⁗',
    'qscr;': '𝓆',
    'quaternions;': 'ℍ',
    'quatint;': '⨖',
    'quest;': '?',
    'questeq;': '≟',
    'quot': '"',
    'quot;': '"',
    'rAarr;': '⇛',
    'rArr;': '⇒',
    'rAtail;': '⤜',
    'rBarr;': '⤏',
    'rHar;': '⥤',
    'race;': '∽̱',
    'racute;': 'ŕ',
    'radic;': '√',
    'raemptyv;': '⦳',
    'rang;': '⟩',
    'rangd;': '⦒',
    'range;': '⦥',
    'rangle;': '⟩',
    'raquo': '»',
    'raquo;': '»',
    'rarr;': '→',
    'rarrap;': '⥵',
    'rarrb;': '⇥',
    'rarrbfs;': '⤠',
    'rarrc;': '⤳',
    'rarrfs;': '⤞',
    'rarrhk;': '↪',
    'rarrlp;': '↬',
    'rarrpl;': '⥅',
    'rarrsim;': '⥴',
    'rarrtl;': '↣',
    'rarrw;': '↝',
    'ratail;': '⤚',
    'ratio;': '∶',
    'rationals;': 'ℚ',
    'rbarr;': '⤍',
    'rbbrk;': '❳',
    'rbrace;': '}',
    'rbrack;': ']',
    'rbrke;': '⦌',
    'rbrksld;': '⦎',
    'rbrkslu;': '⦐',
    'rcaron;': 'ř',
    'rcedil;': 'ŗ',
    'rceil;': '⌉',
    'rcub;': '}',
    'rcy;': 'р',
    'rdca;': '⤷',
    'rdldhar;': '⥩',
    'rdquo;': '”',
    'rdquor;': '”',
    'rdsh;': '↳',
    'real;': 'ℜ',
    'realine;': 'ℛ',
    'realpart;': 'ℜ',
    'reals;': 'ℝ',
    'rect;': '▭',
    'reg': '®',
    'reg;': '®',
    'rfisht;': '⥽',
    'rfloor;': '⌋',
    'rfr;': '𝔯',
    'rhard;': '⇁',
    'rharu;': '⇀',
    'rharul;': '⥬',
    'rho;': 'ρ',
    'rhov;': 'ϱ',
    'rightarrow;': '→',
    'rightarrowtail;': '↣',
    'rightharpoondown;': '⇁',
    'rightharpoonup;': '⇀',
    'rightleftarrows;': '⇄',
    'rightleftharpoons;': '⇌',
    'rightrightarrows;': '⇉',
    'rightsquigarrow;': '↝',
    'rightthreetimes;': '⋌',
    'ring;': '˚',
    'risingdotseq;': '≓',
    'rlarr;': '⇄',
    'rlhar;': '⇌',
    'rlm;': '\u200f',
    'rmoust;': '⎱',
    'rmoustache;': '⎱',
    'rnmid;': '⫮',
    'roang;': '⟭',
    'roarr;': '⇾',
    'robrk;': '⟧',
    'ropar;': '⦆',
    'ropf;': '𝕣',
    'roplus;': '⨮',
    'rotimes;': '⨵',
    'rpar;': ')',
    'rpargt;': '⦔',
    'rppolint;': '⨒',
    'rrarr;': '⇉',
    'rsaquo;': '›',
    'rscr;': '𝓇',
    'rsh;': '↱',
    'rsqb;': ']',
    'rsquo;': '’',
    'rsquor;': '’',
    'rthree;': '⋌',
    'rtimes;': '⋊',
    'rtri;': '▹',
    'rtrie;': '⊵',
    'rtrif;': '▸',
    'rtriltri;': '⧎',
    'ruluhar;': '⥨',
    'rx;': '℞',
    'sacute;': 'ś',
    'sbquo;': '‚',
    'sc;': '≻',
    'scE;': '⪴',
    'scap;': '⪸',
    'scaron;': 'š',
    'sccue;': '≽',
    'sce;': '⪰',
    'scedil;': 'ş',
    'scirc;': 'ŝ',
    'scnE;': '⪶',
    'scnap;': '⪺',
    'scnsim;': '⋩',
    'scpolint;': '⨓',
    'scsim;': '≿',
    'scy;': 'с',
    'sdot;': '⋅',
    'sdotb;': '⊡',
    'sdote;': '⩦',
    'seArr;': '⇘',
    'searhk;': '⤥',
    'searr;': '↘',
    'searrow;': '↘',
    'sect': '§',
    'sect;': '§',
    'semi;': ';',
    'seswar;': '⤩',
    'setminus;': '∖',
    'setmn;': '∖',
    'sext;': '✶',
    'sfr;': '𝔰',
    'sfrown;': '⌢',
    'sharp;': '♯',
    'shchcy;': 'щ',
    'shcy;': 'ш',
    'shortmid;': '∣',
    'shortparallel;': '∥',
    'shy': '\xad',
    'shy;': '\xad',
    'sigma;': 'σ',
    'sigmaf;': 'ς',
    'sigmav;': 'ς',
    'sim;': '∼',
    'simdot;': '⩪',
    'sime;': '≃',
    'simeq;': '≃',
    'simg;': '⪞',
    'simgE;': '⪠',
    'siml;': '⪝',
    'simlE;': '⪟',
    'simne;': '≆',
    'simplus;': '⨤',
    'simrarr;': '⥲',
    'slarr;': '←',
    'smallsetminus;': '∖',
    'smashp;': '⨳',
    'smeparsl;': '⧤',
    'smid;': '∣',
    'smile;': '⌣',
    'smt;': '⪪',
    'smte;': '⪬',
    'smtes;': '⪬︀',
    'softcy;': 'ь',
    'sol;': '/',
    'solb;': '⧄',
    'solbar;': '⌿',
    'sopf;': '𝕤',
    'spades;': '♠',
    'spadesuit;': '♠',
    'spar;': '∥',
    'sqcap;': '⊓',
    'sqcaps;': '⊓︀',
    'sqcup;': '⊔',
    'sqcups;': '⊔︀',
    'sqsub;': '⊏',
    'sqsube;': '⊑',
    'sqsubset;': '⊏',
    'sqsubseteq;': '⊑',
    'sqsup;': '⊐',
    'sqsupe;': '⊒',
    'sqsupset;': '⊐',
    'sqsupseteq;': '⊒',
    'squ;': '□',
    'square;': '□',
    'squarf;': '▪',
    'squf;': '▪',
    'srarr;': '→',
    'sscr;': '𝓈',
    'ssetmn;': '∖',
    'ssmile;': '⌣',
    'sstarf;': '⋆',
    'star;': '☆',
    'starf;': '★',
    'straightepsilon;': 'ϵ',
    'straightphi;': 'ϕ',
    'strns;': '¯',
    'sub;': '⊂',
    'subE;': '⫅',
    'subdot;': '⪽',
    'sube;': '⊆',
    'subedot;': '⫃',
    'submult;': '⫁',
    'subnE;': '⫋',
    'subne;': '⊊',
    'subplus;': '⪿',
    'subrarr;': '⥹',
    'subset;': '⊂',
    'subseteq;': '⊆',
    'subseteqq;': '⫅',
    'subsetneq;': '⊊',
    'subsetneqq;': '⫋',
    'subsim;': '⫇',
    'subsub;': '⫕',
    'subsup;': '⫓',
    'succ;': '≻',
    'succapprox;': '⪸',
    'succcurlyeq;': '≽',
    'succeq;': '⪰',
    'succnapprox;': '⪺',
    'succneqq;': '⪶',
    'succnsim;': '⋩',
    'succsim;': '≿',
    'sum;': '∑',
    'sung;': '♪',
    'sup1': '¹',
    'sup1;': '¹',
    'sup2': '²',
    'sup2;': '²',
    'sup3': '³',
    'sup3;': '³',
    'sup;': '⊃',
    'supE;': '⫆',
    'supdot;': '⪾',
    'supdsub;': '⫘',
    'supe;': '⊇',
    'supedot;': '⫄',
    'suphsol;': '⟉',
    'suphsub;': '⫗',
    'suplarr;': '⥻',
    'supmult;': '⫂',
    'supnE;': '⫌',
    'supne;': '⊋',
    'supplus;': '⫀',
    'supset;': '⊃',
    'supseteq;': '⊇',
    'supseteqq;': '⫆',
    'supsetneq;': '⊋',
    'supsetneqq;': '⫌',
    'supsim;': '⫈',
    'supsub;': '⫔',
    'supsup;': '⫖',
    'swArr;': '⇙',
    'swarhk;': '⤦',
    'swarr;': '↙',
    'swarrow;': '↙',
    'swnwar;': '⤪',
    'szlig': 'ß',
    'szlig;': 'ß',
    'target;': '⌖',
    'tau;': 'τ',
    'tbrk;': '⎴',
    'tcaron;': 'ť',
    'tcedil;': 'ţ',
    'tcy;': 'т',
    'tdot;': '⃛',
    'telrec;': '⌕',
    'tfr;': '𝔱',
    'there4;': '∴',
    'therefore;': '∴',
    'theta;': 'θ',
    'thetasym;': 'ϑ',
    'thetav;': 'ϑ',
    'thickapprox;': '≈',
    'thicksim;': '∼',
    'thinsp;': '\u2009',
    'thkap;': '≈',
    'thksim;': '∼',
    'thorn': 'þ',
    'thorn;': 'þ',
    'tilde;': '˜',
    'times': '×',
    'times;': '×',
    'timesb;': '⊠',
    'timesbar;': '⨱',
    'timesd;': '⨰',
    'tint;': '∭',
    'toea;': '⤨',
    'top;': '⊤',
    'topbot;': '⌶',
    'topcir;': '⫱',
    'topf;': '𝕥',
    'topfork;': '⫚',
    'tosa;': '⤩',
    'tprime;': '‴',
    'trade;': '™',
    'triangle;': '▵',
    'triangledown;': '▿',
    'triangleleft;': '◃',
    'trianglelefteq;': '⊴',
    'triangleq;': '≜',
    'triangleright;': '▹',
    'trianglerighteq;': '⊵',
    'tridot;': '◬',
    'trie;': '≜',
    'triminus;': '⨺',
    'triplus;': '⨹',
    'trisb;': '⧍',
    'tritime;': '⨻',
    'trpezium;': '⏢',
    'tscr;': '𝓉',
    'tscy;': 'ц',
    'tshcy;': 'ћ',
    'tstrok;': 'ŧ',
    'twixt;': '≬',
    'twoheadleftarrow;': '↞',
    'twoheadrightarrow;': '↠',
    'uArr;': '⇑',
    'uHar;': '⥣',
    'uacute': 'ú',
    'uacute;': 'ú',
    'uarr;': '↑',
    'ubrcy;': 'ў',
    'ubreve;': 'ŭ',
    'ucirc': 'û',
    'ucirc;': 'û',
    'ucy;': 'у',
    'udarr;': '⇅',
    'udblac;': 'ű',
    'udhar;': '⥮',
    'ufisht;': '⥾',
    'ufr;': '𝔲',
    'ugrave': 'ù',
    'ugrave;': 'ù',
    'uharl;': '↿',
    'uharr;': '↾',
    'uhblk;': '▀',
    'ulcorn;': '⌜',
    'ulcorner;': '⌜',
    'ulcrop;': '⌏',
    'ultri;': '◸',
    'umacr;': 'ū',
    'uml': '¨',
    'uml;': '¨',
    'uogon;': 'ų',
    'uopf;': '𝕦',
    'uparrow;': '↑',
    'updownarrow;': '↕',
    'upharpoonleft;': '↿',
    'upharpoonright;': '↾',
    'uplus;': '⊎',
    'upsi;': 'υ',
    'upsih;': 'ϒ',
    'upsilon;': 'υ',
    'upuparrows;': '⇈',
    'urcorn;': '⌝',
    'urcorner;': '⌝',
    'urcrop;': '⌎',
    'uring;': 'ů',
    'urtri;': '◹',
    'uscr;': '𝓊',
    'utdot;': '⋰',
    'utilde;': 'ũ',
    'utri;': '▵',
    'utrif;': '▴',
    'uuarr;': '⇈',
    'uuml': 'ü',
    'uuml;': 'ü',
    'uwangle;': '⦧',
    'vArr;': '⇕',
    'vBar;': '⫨',
    'vBarv;': '⫩',
    'vDash;': '⊨',
    'vangrt;': '⦜',
    'varepsilon;': 'ϵ',
    'varkappa;': 'ϰ',
    'varnothing;': '∅',
    'varphi;': 'ϕ',
    'varpi;': 'ϖ',
    'varpropto;': '∝',
    'varr;': '↕',
    'varrho;': 'ϱ',
    'varsigma;': 'ς',
    'varsubsetneq;': '⊊︀',
    'varsubsetneqq;': '⫋︀',
    'varsupsetneq;': '⊋︀',
    'varsupsetneqq;': '⫌︀',
    'vartheta;': 'ϑ',
    'vartriangleleft;': '⊲',
    'vartriangleright;': '⊳',
    'vcy;': 'в',
    'vdash;': '⊢',
    'vee;': '∨',
    'veebar;': '⊻',
    'veeeq;': '≚',
    'vellip;': '⋮',
    'verbar;': '|',
    'vert;': '|',
    'vfr;': '𝔳',
    'vltri;': '⊲',
    'vnsub;': '⊂⃒',
    'vnsup;': '⊃⃒',
    'vopf;': '𝕧',
    'vprop;': '∝',
    'vrtri;': '⊳',
    'vscr;': '𝓋',
    'vsubnE;': '⫋︀',
    'vsubne;': '⊊︀',
    'vsupnE;': '⫌︀',
    'vsupne;': '⊋︀',
    'vzigzag;': '⦚',
    'wcirc;': 'ŵ',
    'wedbar;': '⩟',
    'wedge;': '∧',
    'wedgeq;': '≙',
    'weierp;': '℘',
    'wfr;': '𝔴',
    'wopf;': '𝕨',
    'wp;': '℘',
    'wr;': '≀',
    'wreath;': '≀',
    'wscr;': '𝓌',
    'xcap;': '⋂',
    'xcirc;': '◯',
    'xcup;': '⋃',
    'xdtri;': '▽',
    'xfr;': '𝔵',
    'xhArr;': '⟺',
    'xharr;': '⟷',
    'xi;': 'ξ',
    'xlArr;': '⟸',
    'xlarr;': '⟵',
    'xmap;': '⟼',
    'xnis;': '⋻',
    'xodot;': '⨀',
    'xopf;': '𝕩',
    'xoplus;': '⨁',
    'xotime;': '⨂',
    'xrArr;': '⟹',
    'xrarr;': '⟶',
    'xscr;': '𝓍',
    'xsqcup;': '⨆',
    'xuplus;': '⨄',
    'xutri;': '△',
    'xvee;': '⋁',
    'xwedge;': '⋀',
    'yacute': 'ý',
    'yacute;': 'ý',
    'yacy;': 'я',
    'ycirc;': 'ŷ',
    'ycy;': 'ы',
    'yen': '¥',
    'yen;': '¥',
    'yfr;': '𝔶',
    'yicy;': 'ї',
    'yopf;': '𝕪',
    'yscr;': '𝓎',
    'yucy;': 'ю',
    'yuml': 'ÿ',
    'yuml;': 'ÿ',
    'zacute;': 'ź',
    'zcaron;': 'ž',
    'zcy;': 'з',
    'zdot;': 'ż',
    'zeetrf;': 'ℨ',
    'zeta;': 'ζ',
    'zfr;': '𝔷',
    'zhcy;': 'ж',
    'zigrarr;': '⇝',
    'zopf;': '𝕫',
    'zscr;': '𝓏',
    'zwj;': '\u200d',
    'zwnj;': '\u200c',
}
name2codepoint = {
    'AElig': 198,
    'Aacute': 193,
    'Acirc': 194,
    'Agrave': 192,
    'Alpha': 913,
    'Aring': 197,
    'Atilde': 195,
    'Auml': 196,
    'Beta': 914,
    'Ccedil': 199,
    'Chi': 935,
    'Dagger': 8225,
    'Delta': 916,
    'ETH': 208,
    'Eacute': 201,
    'Ecirc': 202,
    'Egrave': 200,
    'Epsilon': 917,
    'Eta': 919,
    'Euml': 203,
    'Gamma': 915,
    'Iacute': 205,
    'Icirc': 206,
    'Igrave': 204,
    'Iota': 921,
    'Iuml': 207,
    'Kappa': 922,
    'Lambda': 923,
    'Mu': 924,
    'Ntilde': 209,
    'Nu': 925,
    'OElig': 338,
    'Oacute': 211,
    'Ocirc': 212,
    'Ograve': 210,
    'Omega': 937,
    'Omicron': 927,
    'Oslash': 216,
    'Otilde': 213,
    'Ouml': 214,
    'Phi': 934,
    'Pi': 928,
    'Prime': 8243,
    'Psi': 936,
    'Rho': 929,
    'Scaron': 352,
    'Sigma': 931,
    'THORN': 222,
    'Tau': 932,
    'Theta': 920,
    'Uacute': 218,
    'Ucirc': 219,
    'Ugrave': 217,
    'Upsilon': 933,
    'Uuml': 220,
    'Xi': 926,
    'Yacute': 221,
    'Yuml': 376,
    'Zeta': 918,
    'aacute': 225,
    'acirc': 226,
    'acute': 180,
    'aelig': 230,
    'agrave': 224,
    'alefsym': 8501,
    'alpha': 945,
    'amp': 38,
    'and': 8743,
    'ang': 8736,
    'aring': 229,
    'asymp': 8776,
    'atilde': 227,
    'auml': 228,
    'bdquo': 8222,
    'beta': 946,
    'brvbar': 166,
    'bull': 8226,
    'cap': 8745,
    'ccedil': 231,
    'cedil': 184,
    'cent': 162,
    'chi': 967,
    'circ': 710,
    'clubs': 9827,
    'cong': 8773,
    'copy': 169,
    'crarr': 8629,
    'cup': 8746,
    'curren': 164,
    'dArr': 8659,
    'dagger': 8224,
    'darr': 8595,
    'deg': 176,
    'delta': 948,
    'diams': 9830,
    'divide': 247,
    'eacute': 233,
    'ecirc': 234,
    'egrave': 232,
    'empty': 8709,
    'emsp': 8195,
    'ensp': 8194,
    'epsilon': 949,
    'equiv': 8801,
    'eta': 951,
    'eth': 240,
    'euml': 235,
    'euro': 8364,
    'exist': 8707,
    'fnof': 402,
    'forall': 8704,
    'frac12': 189,
    'frac14': 188,
    'frac34': 190,
    'frasl': 8260,
    'gamma': 947,
    'ge': 8805,
    'gt': 62,
    'hArr': 8660,
    'harr': 8596,
    'hearts': 9829,
    'hellip': 8230,
    'iacute': 237,
    'icirc': 238,
    'iexcl': 161,
    'igrave': 236,
    'image': 8465,
    'infin': 8734,
    'int': 8747,
    'iota': 953,
    'iquest': 191,
    'isin': 8712,
    'iuml': 239,
    'kappa': 954,
    'lArr': 8656,
    'lambda': 955,
    'lang': 9001,
    'laquo': 171,
    'larr': 8592,
    'lceil': 8968,
    'ldquo': 8220,
    'le': 8804,
    'lfloor': 8970,
    'lowast': 8727,
    'loz': 9674,
    'lrm': 8206,
    'lsaquo': 8249,
    'lsquo': 8216,
    'lt': 60,
    'macr': 175,
    'mdash': 8212,
    'micro': 181,
    'middot': 183,
    'minus': 8722,
    'mu': 956,
    'nabla': 8711,
    'nbsp': 160,
    'ndash': 8211,
    'ne': 8800,
    'ni': 8715,
    'not': 172,
    'notin': 8713,
    'nsub': 8836,
    'ntilde': 241,
    'nu': 957,
    'oacute': 243,
    'ocirc': 244,
    'oelig': 339,
    'ograve': 242,
    'oline': 8254,
    'omega': 969,
    'omicron': 959,
    'oplus': 8853,
    'or': 8744,
    'ordf': 170,
    'ordm': 186,
    'oslash': 248,
    'otilde': 245,
    'otimes': 8855,
    'ouml': 246,
    'para': 182,
    'part': 8706,
    'permil': 8240,
    'perp': 8869,
    'phi': 966,
    'pi': 960,
    'piv': 982,
    'plusmn': 177,
    'pound': 163,
    'prime': 8242,
    'prod': 8719,
    'prop': 8733,
    'psi': 968,
    'quot': 34,
    'rArr': 8658,
    'radic': 8730,
    'rang': 9002,
    'raquo': 187,
    'rarr': 8594,
    'rceil': 8969,
    'rdquo': 8221,
    'real': 8476,
    'reg': 174,
    'rfloor': 8971,
    'rho': 961,
    'rlm': 8207,
    'rsaquo': 8250,
    'rsquo': 8217,
    'sbquo': 8218,
    'scaron': 353,
    'sdot': 8901,
    'sect': 167,
    'shy': 173,
    'sigma': 963,
    'sigmaf': 962,
    'sim': 8764,
    'spades': 9824,
    'sub': 8834,
    'sube': 8838,
    'sum': 8721,
    'sup': 8835,
    'sup1': 185,
    'sup2': 178,
    'sup3': 179,
    'supe': 8839,
    'szlig': 223,
    'tau': 964,
    'there4': 8756,
    'theta': 952,
    'thetasym': 977,
    'thinsp': 8201,
    'thorn': 254,
    'tilde': 732,
    'times': 215,
    'trade': 8482,
    'uArr': 8657,
    'uacute': 250,
    'uarr': 8593,
    'ucirc': 251,
    'ugrave': 249,
    'uml': 168,
    'upsih': 978,
    'upsilon': 965,
    'uuml': 252,
    'weierp': 8472,
    'xi': 958,
    'yacute': 253,
    'yen': 165,
    'yuml': 255,
    'zeta': 950,
    'zwj': 8205,
    'zwnj': 8204,
}
codepoint2name = {
    34: 'quot',
    38: 'amp',
    60: 'lt',
    62: 'gt',
    160: 'nbsp',
    161: 'iexcl',
    162: 'cent',
    163: 'pound',
    164: 'curren',
    165: 'yen',
    166: 'brvbar',
    167: 'sect',
    168: 'uml',
    169: 'copy',
    170: 'ordf',
    171: 'laquo',
    172: 'not',
    173: 'shy',
    174: 'reg',
    175: 'macr',
    176: 'deg',
    177: 'plusmn',
    178: 'sup2',
    179: 'sup3',
    180: 'acute',
    181: 'micro',
    182: 'para',
    183: 'middot',
    184: 'cedil',
    185: 'sup1',
    186: 'ordm',
    187: 'raquo',
    188: 'frac14',
    189: 'frac12',
    190: 'frac34',
    191: 'iquest',
    192: 'Agrave',
    193: 'Aacute',
    194: 'Acirc',
    195: 'Atilde',
    196: 'Auml',
    197: 'Aring',
    198: 'AElig',
    199: 'Ccedil',
    200: 'Egrave',
    201: 'Eacute',
    202: 'Ecirc',
    203: 'Euml',
    204: 'Igrave',
    205: 'Iacute',
    206: 'Icirc',
    207: 'Iuml',
    208: 'ETH',
    209: 'Ntilde',
    210: 'Ograve',
    211: 'Oacute',
    212: 'Ocirc',
    213: 'Otilde',
    214: 'Ouml',
    215: 'times',
    216: 'Oslash',
    217: 'Ugrave',
    218: 'Uacute',
    219: 'Ucirc',
    220: 'Uuml',
    221: 'Yacute',
    222: 'THORN',
    223: 'szlig',
    224: 'agrave',
    225: 'aacute',
    226: 'acirc',
    227: 'atilde',
    228: 'auml',
    229: 'aring',
    230: 'aelig',
    231: 'ccedil',
    232: 'egrave',
    233: 'eacute',
    234: 'ecirc',
    235: 'euml',
    236: 'igrave',
    237: 'iacute',
    238: 'icirc',
    239: 'iuml',
    240: 'eth',
    241: 'ntilde',
    242: 'ograve',
    243: 'oacute',
    244: 'ocirc',
    245: 'otilde',
    246: 'ouml',
    247: 'divide',
    248: 'oslash',
    249: 'ugrave',
    250: 'uacute',
    251: 'ucirc',
    252: 'uuml',
    253: 'yacute',
    254: 'thorn',
    255: 'yuml',
    338: 'OElig',
    339: 'oelig',
    352: 'Scaron',
    353: 'scaron',
    376: 'Yuml',
    402: 'fnof',
    710: 'circ',
    732: 'tilde',
    913: 'Alpha',
    914: 'Beta',
    915: 'Gamma',
    916: 'Delta',
    917: 'Epsilon',
    918: 'Zeta',
    919: 'Eta',
    920: 'Theta',
    921: 'Iota',
    922: 'Kappa',
    923: 'Lambda',
    924: 'Mu',
    925: 'Nu',
    926: 'Xi',
    927: 'Omicron',
    928: 'Pi',
    929: 'Rho',
    931: 'Sigma',
    932: 'Tau',
    933: 'Upsilon',
    934: 'Phi',
    935: 'Chi',
    936: 'Psi',
    937: 'Omega',
    945: 'alpha',
    946: 'beta',
    947: 'gamma',
    948: 'delta',
    949: 'epsilon',
    950: 'zeta',
    951: 'eta',
    952: 'theta',
    953: 'iota',
    954: 'kappa',
    955: 'lambda',
    956: 'mu',
    957: 'nu',
    958: 'xi',
    959: 'omicron',
    960: 'pi',
    961: 'rho',
    962: 'sigmaf',
    963: 'sigma',
    964: 'tau',
    965: 'upsilon',
    966: 'phi',
    967: 'chi',
    968: 'psi',
    969: 'omega',
    977: 'thetasym',
    978: 'upsih',
    982: 'piv',
    8194: 'ensp',
    8195: 'emsp',
    8201: 'thinsp',
    8204: 'zwnj',
    8205: 'zwj',
    8206: 'lrm',
    8207: 'rlm',
    8211: 'ndash',
    8212: 'mdash',
    8216: 'lsquo',
    8217: 'rsquo',
    8218: 'sbquo',
    8220: 'ldquo',
    8221: 'rdquo',
    8222: 'bdquo',
    8224: 'dagger',
    8225: 'Dagger',
    8226: 'bull',
    8230: 'hellip',
    8240: 'permil',
    8242: 'prime',
    8243: 'Prime',
    8249: 'lsaquo',
    8250: 'rsaquo',
    8254: 'oline',
    8260: 'frasl',
    8364: 'euro',
    8465: 'image',
    8472: 'weierp',
    8476: 'real',
    8482: 'trade',
    8501: 'alefsym',
    8592: 'larr',
    8593: 'uarr',
    8594: 'rarr',
    8595: 'darr',
    8596: 'harr',
    8629: 'crarr',
    8656: 'lArr',
    8657: 'uArr',
    8658: 'rArr',
    8659: 'dArr',
    8660: 'hArr',
    8704: 'forall',
    8706: 'part',
    8707: 'exist',
    8709: 'empty',
    8711: 'nabla',
    8712: 'isin',
    8713: 'notin',
    8715: 'ni',
    8719: 'prod',
    8721: 'sum',
    8722: 'minus',
    8727: 'lowast',
    8730: 'radic',
    8733: 'prop',
    8734: 'infin',
    8736: 'ang',
    8743: 'and',
    8744: 'or',
    8745: 'cap',
    8746: 'cup',
    8747: 'int',
    8756: 'there4',
    8764: 'sim',
    8773: 'cong',
    8776: 'asymp',
    8800: 'ne',
    8801: 'equiv',
    8804: 'le',
    8805: 'ge',
    8834: 'sub',
    8835: 'sup',
    8836: 'nsub',
    8838: 'sube',
    8839: 'supe',
    8853: 'oplus',
    8855: 'otimes',
    8869: 'perp',
    8901: 'sdot',
    8968: 'lceil',
    8969: 'rceil',
    8970: 'lfloor',
    8971: 'rfloor',
    9001: 'lang',
    9002: 'rang',
    9674: 'loz',
    9824: 'spades',
    9827: 'clubs',
    9829: 'hearts',
    9830: 'diams',
}
'''

_HTML = r'''
from html.entities import html5 as _html5

def escape(s: str, quote: bool = True) -> str:
    s = s.replace("&", "&amp;")
    s = s.replace("<", "&lt;")
    s = s.replace(">", "&gt;")
    if quote:
        s = s.replace(chr(34), "&quot;")
        s = s.replace(chr(39), "&#x27;")
    return s

def _invalid_charref(cp: int) -> str:
    # CPython html.unescape replacement table for numeric references.
    if cp == 0:
        return chr(0xFFFD)
    if 0x80 <= cp <= 0x9F:
        table = [0x20AC, 0x81, 0x201A, 0x0192, 0x201E, 0x2026, 0x2020,
                 0x2021, 0x02C6, 0x2030, 0x0160, 0x2039, 0x0152, 0x8D,
                 0x017D, 0x8F, 0x90, 0x2018, 0x2019, 0x201C, 0x201D,
                 0x2022, 0x2013, 0x2014, 0x02DC, 0x2122, 0x0161, 0x203A,
                 0x0153, 0x9D, 0x017E, 0x0178]
        return chr(table[cp - 0x80])
    if 0xD800 <= cp <= 0xDFFF or cp > 0x10FFFF:
        return chr(0xFFFD)
    if cp in (0x0D,):
        return chr(cp)
    if (cp < 0x20 and cp not in (0x09, 0x0A, 0x0C)) or 0x7F <= cp <= 0x9F:
        return ""
    # noncharacters / controls CPython maps to U+FFFD are approximated
    return chr(cp)

def unescape(s: str) -> str:
    if "&" not in s:
        return s
    out = ""
    i = 0
    n = len(s)
    while i < n:
        amp = s.find("&", i)
        if amp < 0:
            out += s[i:]
            break
        out += s[i:amp]
        # numeric reference
        if amp + 1 < n and s[amp + 1] == "#":
            j = amp + 2
            hexmode = j < n and s[j] in "xX"
            if hexmode:
                j += 1
            start = j
            if hexmode:
                while j < n and s[j] in "0123456789abcdefABCDEF":
                    j += 1
            else:
                while j < n and s[j] in "0123456789":
                    j += 1
            if j > start:
                digits = s[start:j]
                cp = int(digits, 16) if hexmode else int(digits)
                if j < n and s[j] == ";":
                    j += 1
                out += _invalid_charref(cp)
                i = j
                continue
            out += "&"
            i = amp + 1
            continue
        # named reference: longest html5 key that prefixes the rest,
        # preferring a semicolon-terminated key when present.
        semi = s.find(";", amp + 1, amp + 34)
        matched = ""
        if semi > amp + 1:
            name = s[amp + 1:semi + 1]
            if name in _html5:
                matched = name
        if matched == "":
            # legacy keys without semicolon, longest first
            limit = n - amp - 1
            if limit > 32:
                limit = 32
            k = limit
            while k >= 1:
                name = s[amp + 1:amp + 1 + k]
                if name in _html5 and not name.endswith(";"):
                    # CPython: a legacy name followed by = or an
                    # alphanumeric is still replaced in text content.
                    matched = name
                    break
                k -= 1
        if matched != "":
            out += _html5[matched]
            i = amp + 1 + len(matched)
        else:
            out += "&"
            i = amp + 1
    return out
'''

_HTML_PARSER = r'''
import html as _html

class HTMLParser:
    def __init__(self, *, convert_charrefs: bool = True) -> None:
        self.convert_charrefs = convert_charrefs
        self._buf = ""
        self._line = 1
        self._col = 0
        self._starttag_text = ""
        self._cdata_tag = ""

    def reset(self) -> None:
        self._buf = ""
        self._line = 1
        self._col = 0
        self._starttag_text = ""
        self._cdata_tag = ""

    def getpos(self) -> tuple[int, int]:
        return (self._line, self._col)

    def get_starttag_text(self) -> str:
        return self._starttag_text

    def handle_starttag(self, tag: str, attrs: list) -> None:
        pass

    def handle_endtag(self, tag: str) -> None:
        pass

    def handle_startendtag(self, tag: str, attrs: list) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        pass

    def handle_comment(self, data: str) -> None:
        pass

    def handle_decl(self, decl: str) -> None:
        pass

    def handle_pi(self, data: str) -> None:
        pass

    def handle_entityref(self, name: str) -> None:
        pass

    def handle_charref(self, name: str) -> None:
        pass

    def unknown_decl(self, data: str) -> None:
        pass

    def feed(self, data: str) -> None:
        self._buf += data
        self._parse(False)

    def close(self) -> None:
        self._parse(True)

    def _advance(self, text: str) -> None:
        for ch in text:
            if ch == "\n":
                self._line += 1
                self._col = 0
            else:
                self._col += 1

    def _emit_data(self, data: str) -> None:
        if data == "":
            return
        if self.convert_charrefs and self._cdata_tag == "":
            self.handle_data(_html.unescape(data))
        elif self.convert_charrefs:
            self.handle_data(data)
        else:
            # split entity/char refs out as callbacks
            i = 0
            while i < len(data):
                amp = data.find("&", i)
                if amp < 0:
                    if i < len(data):
                        self.handle_data(data[i:])
                    break
                if amp > i:
                    self.handle_data(data[i:amp])
                semi = data.find(";", amp + 1)
                if semi < 0 or semi - amp > 32:
                    self.handle_data("&")
                    i = amp + 1
                    continue
                name = data[amp + 1:semi]
                if name.startswith("#"):
                    self.handle_charref(name[1:])
                elif name.isalnum():
                    self.handle_entityref(name)
                else:
                    self.handle_data(data[amp:semi + 1])
                i = semi + 1

    def _parse_attrs(self, text: str) -> list:
        attrs = []
        i = 0
        n = len(text)
        while i < n:
            while i < n and text[i] in " \t\r\n/":
                i += 1
            if i >= n:
                break
            start = i
            while i < n and text[i] not in " \t\r\n/=>":
                i += 1
            name = text[start:i].lower()
            if name == "":
                i += 1
                continue
            while i < n and text[i] in " \t\r\n":
                i += 1
            value = ""
            has_value = False
            if i < n and text[i] == "=":
                has_value = True
                i += 1
                while i < n and text[i] in " \t\r\n":
                    i += 1
                if i < n and text[i] in "\"'":
                    quote = text[i]
                    i += 1
                    start = i
                    while i < n and text[i] != quote:
                        i += 1
                    value = text[start:i]
                    if i < n:
                        i += 1
                else:
                    start = i
                    while i < n and text[i] not in " \t\r\n>":
                        i += 1
                    value = text[start:i]
            if has_value:
                attrs.append((name, _html.unescape(value)))
            else:
                attrs.append((name, None))
        return attrs

    def _parse(self, final: bool) -> None:
        while True:
            buf = self._buf
            if buf == "":
                return
            if self._cdata_tag != "":
                close = "</" + self._cdata_tag
                idx = buf.lower().find(close)
                if idx < 0:
                    if final:
                        self._emit_data(buf)
                        self._advance(buf)
                        self._buf = ""
                    return
                if idx > 0:
                    self._emit_data(buf[:idx])
                    self._advance(buf[:idx])
                    self._buf = buf[idx:]
                self._cdata_tag = ""
                continue
            lt = buf.find("<")
            if lt < 0:
                if final:
                    self._emit_data(buf)
                    self._advance(buf)
                    self._buf = ""
                return
            if lt > 0:
                self._emit_data(buf[:lt])
                self._advance(buf[:lt])
                self._buf = buf[lt:]
                continue
            # buf starts with <
            if buf.startswith("<!--"):
                end = buf.find("-->", 4)
                if end < 0:
                    if final:
                        self.handle_comment(buf[4:])
                        self._advance(buf)
                        self._buf = ""
                    return
                self.handle_comment(buf[4:end])
                self._advance(buf[:end + 3])
                self._buf = buf[end + 3:]
                continue
            if buf.startswith("<![CDATA["):
                end = buf.find("]]>", 9)
                if end < 0:
                    if final:
                        self.unknown_decl(buf[9:])
                        self._advance(buf)
                        self._buf = ""
                    return
                self.unknown_decl("CDATA[" + buf[9:end] + "]")
                self._advance(buf[:end + 3])
                self._buf = buf[end + 3:]
                continue
            if buf.startswith("<!") or buf.startswith("<?"):
                gt = buf.find(">")
                if gt < 0:
                    if final:
                        self._emit_data(buf)
                        self._advance(buf)
                        self._buf = ""
                    return
                inner = buf[2:gt]
                if buf[1] == "!":
                    self.handle_decl(inner)
                else:
                    self.handle_pi(inner)
                self._advance(buf[:gt + 1])
                self._buf = buf[gt + 1:]
                continue
            if buf.startswith("</"):
                gt = buf.find(">")
                if gt < 0:
                    if final:
                        self._emit_data(buf)
                        self._advance(buf)
                        self._buf = ""
                    return
                inner = buf[2:gt].strip()
                tag = inner.split()[0].lower() if inner != "" else ""
                self._advance(buf[:gt + 1])
                self._buf = buf[gt + 1:]
                if tag != "":
                    self.handle_endtag(tag)
                continue
            # start tag: need a letter after <
            if len(buf) < 2:
                if final:
                    self._emit_data(buf)
                    self._advance(buf)
                    self._buf = ""
                return
            if not buf[1].isalpha():
                self._emit_data("<")
                self._advance("<")
                self._buf = buf[1:]
                continue
            # find > respecting quotes
            i = 1
            quote = ""
            gt = -1
            while i < len(buf):
                ch = buf[i]
                if quote != "":
                    if ch == quote:
                        quote = ""
                elif ch in "\"'":
                    quote = ch
                elif ch == ">":
                    gt = i
                    break
                i += 1
            if gt < 0:
                if final:
                    self._emit_data(buf)
                    self._advance(buf)
                    self._buf = ""
                return
            raw = buf[:gt + 1]
            inner = buf[1:gt]
            self._starttag_text = raw
            self._advance(raw)
            self._buf = buf[gt + 1:]
            self_closing = inner.rstrip().endswith("/")
            if self_closing:
                inner = inner.rstrip()[:-1]
            j = 0
            while j < len(inner) and inner[j] not in " \t\r\n/":
                j += 1
            tag = inner[:j].lower()
            attrs = self._parse_attrs(inner[j:])
            if self_closing:
                self.handle_startendtag(tag, attrs)
            else:
                self.handle_starttag(tag, attrs)
                if tag in ("script", "style"):
                    self._cdata_tag = tag
'''

_URLLIB_PARSE = """
# urllib.parse subset (embedded pyaot shim).
# Limits: str inputs only (bytes variants: quote_from_bytes /
# unquote_to_bytes); urlencode takes dict[str, str] (list-of-pairs
# and doseq list values are compile-time type errors); ParseResult /
# SplitResult .port returns -1 when absent instead of None
# (Optional[int] has no representation); encoding/errors other than
# utf-8/replace are accepted but only utf-8 is implemented.

uses_relative = ["", "ftp", "http", "gopher", "nntp", "imap", "wais",
                 "file", "https", "shttp", "mms", "prospero", "rtsp",
                 "rtsps", "rtspu", "sftp", "svn", "svn+ssh", "ws", "wss"]
uses_netloc = ["", "ftp", "http", "gopher", "nntp", "telnet", "imap",
               "wais", "file", "mms", "https", "shttp", "snews",
               "prospero", "rtsp", "rtsps", "rtspu", "rsync", "svn",
               "svn+ssh", "sftp", "nfs", "git", "git+ssh", "ws", "wss",
               "itms-services"]
uses_params = ["", "ftp", "hdl", "prospero", "http", "imap", "https",
               "shttp", "rtsp", "rtsps", "rtspu", "sip", "sips", "mms",
               "sftp", "tel"]
uses_fragment = ["", "ftp", "hdl", "http", "gopher", "news", "nntp",
                 "wais", "https", "shttp", "snews", "file", "prospero"]

_HEX = "0123456789ABCDEF"


def _is_scheme_char(c, first):
    if "a" <= c <= "z" or "A" <= c <= "Z":
        return True
    if first:
        return False
    return ("0" <= c <= "9") or c in "+-."


def _hostinfo(netloc):
    # returns (username, password, hostname, port_str); str fields may
    # be None (NULL) except hostname which is "" when absent... CPython
    # hostname is None when no host; keep None there too.
    userinfo = ""
    hostport = netloc
    at = netloc.rfind("@")
    if at >= 0:
        userinfo = netloc[:at]
        hostport = netloc[at + 1:]
    username = None
    password = None
    if at >= 0:
        colon = userinfo.find(":")
        if colon >= 0:
            username = unquote(userinfo[:colon])
            password = unquote(userinfo[colon + 1:])
        else:
            username = unquote(userinfo)
    hostname = None
    port = ""
    if hostport.startswith("["):
        close = hostport.find("]")
        if close >= 0:
            hostname = hostport[1:close].lower()
            rest = hostport[close + 1:]
            if rest.startswith(":"):
                port = rest[1:]
            elif rest:
                port = rest
        else:
            hostname = hostport.lower()
    elif ":" in hostport:
        host, _sep, port = hostport.partition(":")
        hostname = host.lower() if host else None
    else:
        hostname = hostport.lower() if hostport else None
    return (username, password, hostname, port)


class SplitResult:
    def __init__(self, scheme, netloc, path, query, fragment):
        self.scheme = scheme
        self.netloc = netloc
        self.path = path
        self.query = query
        self.fragment = fragment

    def __len__(self):
        return 5

    def __getitem__(self, index):
        fields = [self.scheme, self.netloc, self.path, self.query,
                  self.fragment]
        return fields[index]

    def __iter__(self):
        return iter([self.scheme, self.netloc, self.path, self.query,
                     self.fragment])

    def __eq__(self, other: SplitResult):
        return (self.scheme == other.scheme
                and self.netloc == other.netloc
                and self.path == other.path
                and self.query == other.query
                and self.fragment == other.fragment)

    def __hash__(self):
        return hash((self.scheme, self.netloc, self.path, self.query,
                     self.fragment))

    def __repr__(self):
        return ("SplitResult(scheme=" + repr(self.scheme)
                + ", netloc=" + repr(self.netloc)
                + ", path=" + repr(self.path)
                + ", query=" + repr(self.query)
                + ", fragment=" + repr(self.fragment) + ")")

    def geturl(self):
        return urlunsplit((self.scheme, self.netloc, self.path,
                           self.query, self.fragment))

    @property
    def username(self):
        return _hostinfo(self.netloc)[0]

    @property
    def password(self):
        return _hostinfo(self.netloc)[1]

    @property
    def hostname(self):
        return _hostinfo(self.netloc)[2]

    @property
    def port(self):
        # -1 when absent (CPython: None; documented deviation)
        port = _hostinfo(self.netloc)[3]
        if port == "":
            return -1
        if not port.isdigit():
            raise ValueError(
                "Port could not be cast to integer value as " + repr(port))
        value = int(port)
        if value > 65535:
            raise ValueError("Port out of range 0-65535")
        return value

    def _replace(self, **kw: str):
        return SplitResult(kw.get("scheme", self.scheme),
                           kw.get("netloc", self.netloc),
                           kw.get("path", self.path),
                           kw.get("query", self.query),
                           kw.get("fragment", self.fragment))


class ParseResult:
    def __init__(self, scheme, netloc, path, params, query, fragment):
        self.scheme = scheme
        self.netloc = netloc
        self.path = path
        self.params = params
        self.query = query
        self.fragment = fragment

    def __len__(self):
        return 6

    def __getitem__(self, index):
        fields = [self.scheme, self.netloc, self.path, self.params,
                  self.query, self.fragment]
        return fields[index]

    def __iter__(self):
        return iter([self.scheme, self.netloc, self.path, self.params,
                     self.query, self.fragment])

    def __eq__(self, other: ParseResult):
        return (self.scheme == other.scheme
                and self.netloc == other.netloc
                and self.path == other.path
                and self.params == other.params
                and self.query == other.query
                and self.fragment == other.fragment)

    def __hash__(self):
        return hash((self.scheme, self.netloc, self.path, self.params,
                     self.query, self.fragment))

    def __repr__(self):
        return ("ParseResult(scheme=" + repr(self.scheme)
                + ", netloc=" + repr(self.netloc)
                + ", path=" + repr(self.path)
                + ", params=" + repr(self.params)
                + ", query=" + repr(self.query)
                + ", fragment=" + repr(self.fragment) + ")")

    def geturl(self):
        return urlunparse((self.scheme, self.netloc, self.path,
                           self.params, self.query, self.fragment))

    @property
    def username(self):
        return _hostinfo(self.netloc)[0]

    @property
    def password(self):
        return _hostinfo(self.netloc)[1]

    @property
    def hostname(self):
        return _hostinfo(self.netloc)[2]

    @property
    def port(self):
        port = _hostinfo(self.netloc)[3]
        if port == "":
            return -1
        if not port.isdigit():
            raise ValueError(
                "Port could not be cast to integer value as " + repr(port))
        value = int(port)
        if value > 65535:
            raise ValueError("Port out of range 0-65535")
        return value

    def _replace(self, **kw: str):
        return ParseResult(kw.get("scheme", self.scheme),
                           kw.get("netloc", self.netloc),
                           kw.get("path", self.path),
                           kw.get("params", self.params),
                           kw.get("query", self.query),
                           kw.get("fragment", self.fragment))


def _clean_url(url):
    # CPython strips ASCII tab/newline anywhere and leading C0/space.
    out = ""
    for c in url:
        if c not in "\\t\\r\\n":
            out += c
    i = 0
    while i < len(out) and out[i] <= " ":
        i += 1
    return out[i:]


def urlsplit(url, scheme="", allow_fragments=True):
    url = _clean_url(url)
    fragment = ""
    if allow_fragments and "#" in url:
        url, _sep, fragment = url.partition("#")
    # scheme
    colon = url.find(":")
    if colon > 0:
        candidate = url[:colon]
        ok = _is_scheme_char(candidate[0], True)
        for c in candidate[1:]:
            if not _is_scheme_char(c, False):
                ok = False
        # a "/" "?" before ":" means no scheme (handled by char check
        # since those are not scheme chars)
        if ok:
            scheme = candidate.lower()
            url = url[colon + 1:]
    netloc = ""
    if url.startswith("//"):
        rest = url[2:]
        end = len(rest)
        for delim in "/?":
            pos = rest.find(delim)
            if pos >= 0 and pos < end:
                end = pos
        netloc = rest[:end]
        url = rest[end:]
    query = ""
    if "?" in url:
        url, _sep, query = url.partition("?")
    return SplitResult(scheme, netloc, url, query, fragment)


def urlparse(url, scheme="", allow_fragments=True):
    parts = urlsplit(url, scheme, allow_fragments)
    path = parts.path
    params = ""
    if parts.scheme in uses_params and ";" in path:
        slash = path.rfind("/")
        semi = path.find(";", slash)
        if semi >= 0:
            params = path[semi + 1:]
            path = path[:semi]
    return ParseResult(parts.scheme, parts.netloc, path, params,
                       parts.query, parts.fragment)


def urlunsplit(components):
    scheme, netloc, path, query, fragment = components
    url = ""
    if scheme:
        url += scheme + ":"
    if netloc != "" or (scheme in uses_netloc and path[:2] != "//"):
        if path != "" and not path.startswith("/"):
            url += "//" + netloc + "/" + path
        else:
            url += "//" + netloc + path
    elif path:
        url += path
    if query:
        url += "?" + query
    if fragment:
        url += "#" + fragment
    return url


def urlunparse(components):
    scheme, netloc, path, params, query, fragment = components
    if params:
        path = path + ";" + params
    return urlunsplit((scheme, netloc, path, query, fragment))


def _remove_dot_segments(path):
    # RFC 3986 style, matching CPython urljoin behaviour for the
    # common cases (CPython keeps a trailing "/." -> "/" etc.).
    if not path:
        return path
    leading = path.startswith("/")
    trailing = path.endswith("/") or path.endswith("/.") \
        or path.endswith("/..")
    out: list[str] = []
    for seg in path.split("/"):
        if seg == ".":
            continue
        if seg == "..":
            if out:
                out.pop()
            continue
        if seg == "":
            continue
        out.append(seg)
    result = "/".join(out)
    if leading:
        result = "/" + result
    if trailing and not result.endswith("/"):
        result += "/"
    if result == "" and leading:
        result = "/"
    return result


def urljoin(base, url, allow_fragments=True):
    if not base:
        return url
    if not url:
        return base
    b = urlsplit(base, "", allow_fragments)
    u = urlsplit(url, b.scheme, allow_fragments)
    if u.scheme != b.scheme or u.scheme not in uses_relative:
        return url
    if u.netloc:
        return urlunsplit((u.scheme, u.netloc,
                           _remove_dot_segments(u.path), u.query,
                           u.fragment))
    if u.path == "":
        path = b.path
        query = u.query if u.query else b.query
        return urlunsplit((b.scheme, b.netloc, path, query, u.fragment))
    if u.path.startswith("/"):
        path = _remove_dot_segments(u.path)
    else:
        base_dir = b.path
        slash = base_dir.rfind("/")
        if slash >= 0:
            base_dir = base_dir[:slash + 1]
        else:
            base_dir = ""
            if b.netloc:
                base_dir = "/"
        path = _remove_dot_segments(base_dir + u.path)
    return urlunsplit((b.scheme, b.netloc, path, u.query, u.fragment))


def quote_from_bytes(data, safe="/"):
    out = ""
    for byte in data:
        c = chr(byte)
        if c.isalnum() and byte < 128 or c in "_.-~" or c in safe:
            out += c
        else:
            out += "%" + _HEX[byte // 16] + _HEX[byte % 16]
    return out


def quote(string, safe="/", encoding: str = None, errors: str = None):
    if encoding is not None and encoding not in ("utf-8", "utf8"):
        raise LookupError("unknown encoding: " + encoding)
    return quote_from_bytes(string.encode(), safe)


def quote_plus(string, safe="", encoding: str = None, errors: str = None):
    if encoding is not None and encoding not in ("utf-8", "utf8"):
        raise LookupError("unknown encoding: " + encoding)
    out = ""
    for byte in string.encode():
        c = chr(byte)
        if c == " ":
            out += "+"
        elif c.isalnum() and byte < 128 or c in "_.-~" or c in safe:
            out += c
        else:
            out += "%" + _HEX[byte // 16] + _HEX[byte % 16]
    return out


def _hexval(c):
    if "0" <= c <= "9":
        return ord(c) - 48
    if "a" <= c <= "f":
        return ord(c) - 87
    if "A" <= c <= "F":
        return ord(c) - 55
    return -1


def unquote_to_bytes(string):
    data = bytearray()
    i = 0
    raw = string.encode()
    while i < len(raw):
        if raw[i] == 37 and i + 2 < len(raw) \
                and _hexval(chr(raw[i + 1])) >= 0 \
                and _hexval(chr(raw[i + 2])) >= 0:
            data.append(_hexval(chr(raw[i + 1])) * 16
                        + _hexval(chr(raw[i + 2])))
            i += 3
        else:
            data.append(raw[i])
            i += 1
    return bytes(data)


def unquote(string, encoding="utf-8", errors="replace"):
    if encoding not in ("utf-8", "utf8"):
        raise LookupError("unknown encoding: " + encoding)
    return unquote_to_bytes(string).decode()


def unquote_plus(string, encoding="utf-8", errors="replace"):
    return unquote(string.replace("+", " "), encoding, errors)


def urlencode(query, doseq=False, safe="", encoding: str = None, errors: str = None,
              quote_via: str = None):
    # query: dict[str, str]. quote_via callables are not supported
    # (passing one is a compile-time type error); quote_plus is
    # always used, as in CPython's default. doseq has no effect
    # for str values (list values are a compile-time type error).
    if quote_via is not None:
        raise ValueError("pyaot: urlencode quote_via is not supported")
    parts: list[str] = []
    for key, value in query.items():
        k = quote_plus(str(key), safe)
        v = quote_plus(str(value), safe)
        parts.append(k + "=" + v)
    return "&".join(parts)


def parse_qsl(qs, keep_blank_values=False, strict_parsing=False,
              encoding="utf-8", errors="replace", max_num_fields: int = -1,
              separator="&"):
    if max_num_fields < -1:
        raise ValueError("Max number of fields must be non-negative")
    pairs: list = []
    if not qs:
        return pairs
    fields = qs.split(separator)
    if max_num_fields >= 0 and len(fields) > max_num_fields:
        raise ValueError("Max number of fields exceeded")
    for field in fields:
        if not field and not strict_parsing:
            continue
        if "=" in field:
            name, _sep, value = field.partition("=")
        elif strict_parsing:
            raise ValueError("bad query field: " + repr(field))
        else:
            name = field
            value = ""
        if not value and not keep_blank_values:
            continue
        pairs.append((unquote_plus(name, encoding, errors),
                      unquote_plus(value, encoding, errors)))
    return pairs


def parse_qs(qs, keep_blank_values=False, strict_parsing=False,
             encoding="utf-8", errors="replace", max_num_fields: int = -1,
             separator="&"):
    result = {}
    for name, value in parse_qsl(qs, keep_blank_values, strict_parsing,
                                 encoding, errors, max_num_fields,
                                 separator):
        if name in result:
            result[name].append(value)
        else:
            result[name] = [value]
    return result
"""

_URLLIB_ERROR = """
# urllib.error subset (embedded pyaot shim).

class URLError(OSError):
    def __init__(self, reason: str, filename: str = None):
        self.reason = reason
        self.filename = filename
        super().__init__(reason)

    def __str__(self):
        return "<urlopen error " + str(self.reason) + ">"


class HTTPError(URLError):
    def __init__(self, url: str, code: int, msg: str, hdrs: dict, fp: str):
        self.url = url
        self.code = code
        self.msg = msg
        self.hdrs = hdrs
        self.fp = fp
        self.filename = url
        self.reason = msg

    def __str__(self):
        return "HTTP Error " + str(self.code) + ": " + self.msg


class ContentTooShortError(URLError):
    def __init__(self, msg: str, content: bytes):
        self.content = content
        self.reason = msg
        self.filename = None

    def __str__(self):
        return str(self.reason)
"""

_URLLIB_REQUEST = """
# urllib.request subset (embedded pyaot shim).
# Request objects and pathname helpers are real. urlopen() and the
# opener machinery do NOT fake network access: they raise
# URLError("pyaot: urllib.request.urlopen is not implemented ...")
# so compiled programs fail loudly instead of receiving invented
# data. No socket/TLS stack is available to compiled programs.
from urllib.error import URLError
from urllib.parse import urlsplit, quote, unquote


class Request:
    def __init__(self, url, data: bytes = None, headers: dict = None,
                 origin_req_host: str = None, unverifiable=False,
                 method: str = None):
        self.full_url = url
        self.data = data
        self.headers: dict[str, str] = {}
        self.unverifiable = unverifiable
        self.origin_req_host = origin_req_host
        if headers is not None:
            for key, value in headers.items():
                self.add_header(key, value)
        if method is None:
            self.method = "POST" if data is not None else "GET"
        else:
            self.method = method.upper()

    def get_method(self):
        return self.method

    def add_header(self, key: str, val: str):
        self.headers[key.capitalize()] = val

    def add_unredirected_header(self, key: str, val: str):
        self.headers[key.capitalize()] = val

    def has_header(self, header_name: str):
        # CPython: add_header capitalizes the stored key, but
        # has/get/remove look up the name exactly as given.
        return header_name in self.headers

    def get_header(self, header_name: str, default: str = None):
        return self.headers.get(header_name, default)

    def remove_header(self, header_name: str):
        if header_name in self.headers:
            del self.headers[header_name]

    def header_items(self):
        return list(self.headers.items())

    @property
    def host(self):
        return urlsplit(self.full_url).netloc

    @property
    def type(self):
        return urlsplit(self.full_url).scheme

    @property
    def selector(self):
        parts = urlsplit(self.full_url)
        selector = parts.path if parts.path else "/"
        if parts.query:
            selector += "?" + parts.query
        return selector

    def __repr__(self):
        return ("<urllib.request.Request object: " + self.method
                + " " + self.full_url + ">")


def urlopen(url, data=None, timeout=None, cafile=None, capath=None,
            cadefault=False, context=None) -> Any:
    raise URLError(
        "pyaot: urllib.request.urlopen is not implemented "
        "(no network stack in compiled programs)")


def urlretrieve(url, filename=None, reporthook=None, data=None) -> Any:
    raise URLError(
        "pyaot: urllib.request.urlretrieve is not implemented "
        "(no network stack in compiled programs)")


def build_opener(*handlers) -> Any:
    raise URLError(
        "pyaot: urllib.request.build_opener is not implemented "
        "(no network stack in compiled programs)")


def install_opener(opener):
    raise URLError(
        "pyaot: urllib.request.install_opener is not implemented "
        "(no network stack in compiled programs)")


def pathname2url(pathname: str):
    return quote(pathname)


def url2pathname(url: str):
    return unquote(url)
"""

_URLLIB = """
# urllib package (embedded pyaot shim): see urllib.parse /
# urllib.request / urllib.error.
"""

_IO = '# io subset (embedded pyaot shim): StringIO / BytesIO.\n# Limits: newline translation is not performed (newline argument\n# accepted, values other than None/""/"\\n" raise ValueError);\n# TextIOWrapper/BufferedReader etc. are not provided.\n\nSEEK_SET = 0\nSEEK_CUR = 1\nSEEK_END = 2\n\n\nclass UnsupportedOperation(OSError):\n    pass\n\n\nclass IOBase:\n    def readable(self):\n        return False\n\n    def writable(self):\n        return False\n\n    def seekable(self):\n        return False\n\n    def flush(self):\n        pass\n\n    def close(self):\n        self._closed = True\n\n    @property\n    def closed(self):\n        return self._closed\n\n    def __enter__(self):\n        return self\n\n    def __exit__(self, exc_type: str, exc_val: str, exc_tb: str):\n        self.close()\n        return False\n\n\nclass StringIO(IOBase):\n    def __init__(self, initial_value: str = "", newline: str = "\\n"):\n        if newline not in (None, "", "\\n"):\n            raise ValueError(\n                "pyaot: io.StringIO newline translation is not supported")\n        self._buf = initial_value\n        self._pos = 0\n        self._closed = False\n\n    def _check(self):\n        if self._closed:\n            raise ValueError("I/O operation on closed file.")\n\n    def readable(self):\n        return True\n\n    def writable(self):\n        return True\n\n    def seekable(self):\n        return True\n\n    def write(self, s: str):\n        self._check()\n        if self._pos > len(self._buf):\n            self._buf += "\\x00" * (self._pos - len(self._buf))\n        end = self._pos + len(s)\n        if end >= len(self._buf):\n            self._buf = self._buf[:self._pos] + s\n        else:\n            self._buf = self._buf[:self._pos] + s + self._buf[end:]\n        self._pos = end\n        return len(s)\n\n    def writelines(self, lines: list[str]):\n        for line in lines:\n            self.write(line)\n\n    def read(self, size: int = -1):\n        self._check()\n        if size < 0:\n            size = len(self._buf) - self._pos\n        if size < 0:\n            size = 0\n        result = self._buf[self._pos:self._pos + size]\n        self._pos += len(result)\n        return result\n\n    def readline(self, size: int = -1):\n        self._check()\n        if self._pos >= len(self._buf):\n            return ""\n        nl = self._buf.find("\\n", self._pos)\n        end = len(self._buf) if nl < 0 else nl + 1\n        if size >= 0 and end - self._pos > size:\n            end = self._pos + size\n        result = self._buf[self._pos:end]\n        self._pos = end\n        return result\n\n    def readlines(self, hint: int = -1):\n        lines: list[str] = []\n        total = 0\n        while True:\n            line = self.readline()\n            if line == "":\n                break\n            lines.append(line)\n            total += len(line)\n            if hint > 0 and total >= hint:\n                break\n        return lines\n\n    def seek(self, offset: int, whence: int = 0):\n        self._check()\n        if whence == 0:\n            pos = offset\n        elif whence == 1:\n            pos = self._pos + offset\n        elif whence == 2:\n            pos = len(self._buf) + offset\n        else:\n            raise ValueError("invalid whence (" + str(whence)\n                             + ", should be 0, 1 or 2)")\n        if pos < 0:\n            raise ValueError("negative seek position " + str(pos))\n        self._pos = pos\n        return pos\n\n    def tell(self):\n        self._check()\n        return self._pos\n\n    def truncate(self, size: int = -1):\n        self._check()\n        if size < 0:\n            size = self._pos\n        if size < len(self._buf):\n            self._buf = self._buf[:size]\n        return size\n\n    def getvalue(self):\n        self._check()\n        return self._buf\n\n    def __iter__(self):\n        return self\n\n    def __next__(self):\n        line = self.readline()\n        if line == "":\n            raise StopIteration\n        return line\n\n\nclass BytesIO(IOBase):\n    def __init__(self, initial_bytes: bytes = b""):\n        self._buf = bytearray(initial_bytes)\n        self._pos = 0\n        self._closed = False\n\n    def _check(self):\n        if self._closed:\n            raise ValueError("I/O operation on closed file.")\n\n    def readable(self):\n        return True\n\n    def writable(self):\n        return True\n\n    def seekable(self):\n        return True\n\n    def write(self, b: bytes):\n        self._check()\n        data = bytes(b)\n        if self._pos > len(self._buf):\n            self._buf += bytearray(self._pos - len(self._buf))\n        end = self._pos + len(data)\n        if end >= len(self._buf):\n            self._buf = self._buf[:self._pos] + bytearray(data)\n        else:\n            self._buf = (self._buf[:self._pos] + bytearray(data)\n                         + self._buf[end:])\n        self._pos = end\n        return len(data)\n\n    def writelines(self, lines: list[bytes]):\n        for line in lines:\n            self.write(line)\n\n    def read(self, size: int = -1):\n        self._check()\n        if size < 0:\n            size = len(self._buf) - self._pos\n        if size < 0:\n            size = 0\n        result = bytes(self._buf[self._pos:self._pos + size])\n        self._pos += len(result)\n        return result\n\n    def readline(self, size: int = -1):\n        self._check()\n        if self._pos >= len(self._buf):\n            return b""\n        nl = bytes(self._buf).find(b"\\n", self._pos)\n        end = len(self._buf) if nl < 0 else nl + 1\n        if size >= 0 and end - self._pos > size:\n            end = self._pos + size\n        result = bytes(self._buf[self._pos:end])\n        self._pos = end\n        return result\n\n    def readlines(self, hint: int = -1):\n        lines: list = []\n        total = 0\n        while True:\n            line = self.readline()\n            if line == b"":\n                break\n            lines.append(line)\n            total += len(line)\n            if hint > 0 and total >= hint:\n                break\n        return lines\n\n    def seek(self, offset: int, whence: int = 0):\n        self._check()\n        if whence == 0:\n            pos = offset\n        elif whence == 1:\n            pos = self._pos + offset\n        elif whence == 2:\n            pos = len(self._buf) + offset\n        else:\n            raise ValueError("invalid whence (" + str(whence)\n                             + ", should be 0, 1 or 2)")\n        if pos < 0:\n            raise ValueError("negative seek position " + str(pos))\n        self._pos = pos\n        return pos\n\n    def tell(self):\n        self._check()\n        return self._pos\n\n    def truncate(self, size: int = -1):\n        self._check()\n        if size < 0:\n            size = self._pos\n        if size < len(self._buf):\n            self._buf = self._buf[:size]\n        return size\n\n    def getvalue(self):\n        self._check()\n        return bytes(self._buf)\n\n    def getbuffer(self):\n        self._check()\n        return bytes(self._buf)\n\n    def __iter__(self):\n        return self\n\n    def __next__(self):\n        line = self.readline()\n        if line == b"":\n            raise StopIteration\n        return line\n'

_STRING = '# string subset (embedded pyaot shim): constants, capwords, Template.\n# Limits: Template mapping values must be str (dict[str, str]);\n# Formatter is not provided.\n\nascii_lowercase = "abcdefghijklmnopqrstuvwxyz"\nascii_uppercase = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"\nascii_letters = ascii_lowercase + ascii_uppercase\ndigits = "0123456789"\nhexdigits = "0123456789abcdefABCDEF"\noctdigits = "01234567"\npunctuation = "!\\"#$%&\'()*+,-./:;<=>?@[\\\\]^_`{|}~"\nwhitespace = " \\t\\n\\r\\x0b\\x0c"\nprintable = digits + ascii_letters + punctuation + whitespace\n\n\ndef capwords(s: str, sep: str = None):\n    if sep is None:\n        words = s.split()\n        sep = " "\n    else:\n        words = s.split(sep)\n    return sep.join([word.capitalize() for word in words])\n\n\ndef _is_id_start(c: str):\n    return c == "_" or "a" <= c <= "z" or "A" <= c <= "Z"\n\n\ndef _is_id_char(c: str):\n    return _is_id_start(c) or "0" <= c <= "9"\n\n\nclass Template:\n    def __init__(self, template: str):\n        self.template = template\n\n    def _substitute(self, mapping: dict[str, str], safe: bool):\n        out = ""\n        i = 0\n        s = self.template\n        while i < len(s):\n            if s[i] != "$":\n                out += s[i]\n                i += 1\n                continue\n            if i + 1 < len(s) and s[i + 1] == "$":\n                out += "$"\n                i += 2\n                continue\n            if i + 1 < len(s) and s[i + 1] == "{":\n                close = s.find("}", i + 2)\n                if close < 0:\n                    if safe:\n                        out += s[i:]\n                        break\n                    raise ValueError(\n                        "Invalid placeholder in string: line 1, col "\n                        + str(i + 1))\n                name = s[i + 2:close]\n                if name in mapping:\n                    out += str(mapping[name])\n                elif safe:\n                    out += s[i:close + 1]\n                else:\n                    raise KeyError(name)\n                i = close + 1\n                continue\n            j = i + 1\n            if j < len(s) and _is_id_start(s[j]):\n                j += 1\n                while j < len(s) and _is_id_char(s[j]):\n                    j += 1\n                name = s[i + 1:j]\n                if name in mapping:\n                    out += str(mapping[name])\n                elif safe:\n                    out += s[i:j]\n                else:\n                    raise KeyError(name)\n                i = j\n                continue\n            if safe:\n                out += "$"\n                i += 1\n            else:\n                raise ValueError(\n                    "Invalid placeholder in string: line 1, col "\n                    + str(i + 1))\n        return out\n\n    def substitute(self, mapping: dict[str, str] = None, **kw: str):\n        merged: dict[str, str] = {}\n        if mapping is not None:\n            for key, value in mapping.items():\n                merged[key] = value\n        for key, value in kw.items():\n            merged[key] = value\n        return self._substitute(merged, False)\n\n    def safe_substitute(self, mapping: dict[str, str] = None, **kw: str):\n        merged: dict[str, str] = {}\n        if mapping is not None:\n            for key, value in mapping.items():\n                merged[key] = value\n        for key, value in kw.items():\n            merged[key] = value\n        return self._substitute(merged, True)\n'

_ABC = '# abc subset (embedded pyaot shim).\n# @abstractmethod is recognised by the compiler: instantiating a\n# class whose abstract methods are not all overridden raises\n# TypeError, as in CPython. ABCMeta.register / virtual subclassing\n# is not supported (register() raises TypeError).\n\n\nclass ABC:\n    pass\n\n\nclass ABCMeta:\n    def register(self, subclass: str):\n        raise TypeError(\n            "pyaot: abc.ABCMeta.register (virtual subclassing) "\n            "is not supported")\n\n\ndef abstractmethod(funcobj: str):\n    # Only used as @abstractmethod, which the compiler handles\n    # directly; this body is never called for that use.\n    raise TypeError(\n        "pyaot: abc.abstractmethod is only supported as a decorator")\n'

_LOGGING = '# logging subset (embedded pyaot shim).\n# Supported: getLogger hierarchy/propagation, Logger\n# debug/info/warning/error/critical/exception/log with %-args,\n# basicConfig, Formatter (%-style; {-style basic), Handler /\n# StreamHandler / FileHandler / NullHandler, Filter, levels,\n# LoggerAdapter, disable, getLevelName/addLevelName.\n# Limits (documented deviations):\n# - %-args to one Logger method must have one consistent static\n#   type across calls in a program (pyaot static typing).\n# - StreamHandler stream must be a real file (sys.stdout,\n#   sys.stderr, open(...)); io.StringIO is a compile-time type\n#   error. Use FileHandler or stream=sys.stdout for capture.\n# - LogRecord pathname/filename/module/lineno/funcName are\n#   ""/0 (no caller introspection); thread/process are 0/pid.\n# - exc_info formatting is "TypeName: message" (no traceback).\n# - dictConfig/fileConfig and custom handler classes defined by\n#   subclassing Handler work for emit(), but handler filters must\n#   be Filter instances (callables are a type error).\nimport os\nimport sys\nimport time\nfrom typing import Any\n\nCRITICAL = 50\nFATAL = CRITICAL\nERROR = 40\nWARNING = 30\nWARN = WARNING\nINFO = 20\nDEBUG = 10\nNOTSET = 0\n\nBASIC_FORMAT = "%(levelname)s:%(name)s:%(message)s"\n\n_level_names: dict[int, str] = {\n    CRITICAL: "CRITICAL", ERROR: "ERROR", WARNING: "WARNING",\n    INFO: "INFO", DEBUG: "DEBUG", NOTSET: "NOTSET",\n}\n_name_levels: dict[str, int] = {\n    "CRITICAL": CRITICAL, "FATAL": CRITICAL, "ERROR": ERROR,\n    "WARNING": WARNING, "WARN": WARNING, "INFO": INFO,\n    "DEBUG": DEBUG, "NOTSET": NOTSET,\n}\n\nraiseExceptions = True\n\n\ndef getLevelName(level: int):\n    if level in _level_names:\n        return _level_names[level]\n    return "Level " + str(level)\n\n\ndef addLevelName(level: int, levelName: str):\n    _level_names[level] = levelName\n    _name_levels[levelName] = level\n\n\ndef _check_level(level: int):\n    return level\n\n\nclass LogRecord:\n    def __init__(self, name: str, level: int, pathname: str,\n                 lineno: int, msg: str, args: list, exc_info: tuple[str, str, str]):\n        self.name = name\n        self.levelno = level\n        self.levelname = getLevelName(level)\n        self.pathname = pathname\n        self.filename = pathname\n        self.module = ""\n        self.lineno = lineno\n        self.funcName = ""\n        self.msg = msg\n        self.args: list = args\n        self.exc_info: tuple[str, str, str] = exc_info\n        self.exc_text: str = None\n        self.stack_info: str = None\n        self.created = time.time()\n        self.msecs = (self.created - int(self.created)) * 1000.0\n        self.relativeCreated = 0.0\n        self.thread = 0\n        self.threadName = "MainThread"\n        self.process = os.getpid()\n        self.processName = "MainProcess"\n        self.message = self.getMessage()\n\n    def getMessage(self):\n        # Logger._log pre-formats %-args into msg (record.args is\n        # empty); a directly constructed LogRecord returns msg as-is.\n        return self.msg\n\n\nclass Filter:\n    def __init__(self, name: str = ""):\n        self.name = name\n\n    def filter(self, record: LogRecord):\n        if self.name == "":\n            return True\n        return record.name == self.name or record.name.startswith(\n            self.name + ".")\n\n\nclass Formatter:\n    def __init__(self, fmt: str = None, datefmt: str = None,\n                 style: str = "%", validate: bool = True):\n        if style not in ("%", "{"):\n            raise ValueError("Style must be one of: %,{")\n        self._fmt = fmt\n        self.datefmt = datefmt\n        self._style = style\n\n    def usesTime(self):\n        return self._fmt is not None and "asctime" in self._fmt\n\n    def formatTime(self, record: LogRecord, datefmt: str = None):\n        fmt = datefmt if datefmt is not None else self.datefmt\n        if fmt is not None:\n            return time.strftime(fmt, time.localtime(record.created))\n        base = time.strftime("%Y-%m-%d %H:%M:%S",\n                             time.localtime(record.created))\n        return base + ",%03d" % int(record.msecs)\n\n    def formatException(self, exc_info: tuple[str, str, str]):\n        # No traceback is available in compiled programs.\n        if exc_info[0] == "None":\n            return ""\n        if exc_info[1]:\n            return exc_info[0] + ": " + exc_info[1]\n        return exc_info[0]\n\n    def formatStack(self, stack_info: str):\n        return stack_info\n\n    def _field(self, record: LogRecord, name: str, spec: str):\n        # spec like "s", "d", "03d", ".3f", "-10s"\n        if name in ("name", "levelname", "message", "pathname",\n                    "filename", "module", "funcName", "threadName",\n                    "processName", "asctime"):\n            if name == "message":\n                value = record.getMessage()\n            elif name == "asctime":\n                value = self.formatTime(record)\n            elif name == "name":\n                value = record.name\n            elif name == "levelname":\n                value = record.levelname\n            elif name == "pathname":\n                value = record.pathname\n            elif name == "filename":\n                value = record.filename\n            elif name == "module":\n                value = record.module\n            elif name == "funcName":\n                value = record.funcName\n            elif name == "threadName":\n                value = record.threadName\n            else:\n                value = record.processName\n            return ("%" + spec) % value\n        if name in ("levelno", "lineno", "thread", "process"):\n            if name == "levelno":\n                ivalue = record.levelno\n            elif name == "lineno":\n                ivalue = record.lineno\n            elif name == "thread":\n                ivalue = record.thread\n            else:\n                ivalue = record.process\n            return ("%" + spec) % ivalue\n        if name in ("created", "msecs", "relativeCreated"):\n            if name == "created":\n                fvalue = record.created\n            elif name == "msecs":\n                fvalue = record.msecs\n            else:\n                fvalue = record.relativeCreated\n            return ("%" + spec) % fvalue\n        raise KeyError(name)\n\n    def format(self, record: LogRecord):\n        record.message = record.getMessage()\n        if self._fmt is None:\n            result = record.message\n        elif self._style == "{":\n            result = self._format_brace(record)\n        else:\n            result = self._format_percent(record)\n        if record.exc_info is not None and record.exc_info[0] != "None":\n            if record.exc_text is None:\n                record.exc_text = self.formatException(record.exc_info)\n            if record.exc_text:\n                if result.endswith("\\n"):\n                    result = result + record.exc_text\n                else:\n                    result = result + "\\n" + record.exc_text\n        if record.stack_info:\n            if result.endswith("\\n"):\n                result = result + record.stack_info\n            else:\n                result = result + "\\n" + record.stack_info\n        return result\n\n    def _format_percent(self, record: LogRecord):\n        fmt = self._fmt\n        out = ""\n        i = 0\n        while i < len(fmt):\n            if fmt[i] != "%":\n                out += fmt[i]\n                i += 1\n                continue\n            if i + 1 < len(fmt) and fmt[i + 1] == "%":\n                out += "%"\n                i += 2\n                continue\n            if i + 1 < len(fmt) and fmt[i + 1] == "(":\n                close = fmt.find(")", i + 2)\n                if close < 0:\n                    raise ValueError("incomplete format key")\n                name = fmt[i + 2:close]\n                j = close + 1\n                spec = ""\n                while j < len(fmt) and fmt[j] in "#0- +":\n                    spec += fmt[j]\n                    j += 1\n                while j < len(fmt) and fmt[j].isdigit():\n                    spec += fmt[j]\n                    j += 1\n                if j < len(fmt) and fmt[j] == ".":\n                    spec += fmt[j]\n                    j += 1\n                    while j < len(fmt) and fmt[j].isdigit():\n                        spec += fmt[j]\n                        j += 1\n                if j >= len(fmt):\n                    raise ValueError("incomplete format")\n                spec += fmt[j]\n                out += self._field(record, name, spec)\n                i = j + 1\n                continue\n            raise ValueError("unsupported format string in logging "\n                             "Formatter: " + fmt)\n        return out\n\n    def _format_brace(self, record: LogRecord):\n        fmt = self._fmt\n        out = ""\n        i = 0\n        while i < len(fmt):\n            if fmt[i] == "{":\n                close = fmt.find("}", i + 1)\n                if close < 0:\n                    raise ValueError("incomplete format")\n                inner = fmt[i + 1:close]\n                name, _sep, spec = inner.partition(":")\n                out += self._field(record, name, spec if spec else "s")\n                i = close + 1\n            elif fmt[i] == "}" and i + 1 < len(fmt) and fmt[i + 1] == "}":\n                out += "}"\n                i += 2\n            else:\n                out += fmt[i]\n                i += 1\n        return out\n\n\nclass Handler:\n    def __init__(self, level: int = NOTSET):\n        self.level = level\n        self.formatter: Formatter = None\n        self.filters: list[Filter] = []\n        self.name: str = None\n\n    def setLevel(self, level: int):\n        self.level = level\n\n    def setFormatter(self, formatter: Formatter):\n        self.formatter = formatter\n\n    def addFilter(self, flt: Filter):\n        if flt not in self.filters:\n            self.filters.append(flt)\n\n    def removeFilter(self, flt: Filter):\n        if flt in self.filters:\n            self.filters.remove(flt)\n\n    def filter(self, record: LogRecord):\n        for f in self.filters:\n            if not f.filter(record):\n                return False\n        return True\n\n    def format(self, record: LogRecord):\n        if self.formatter is not None:\n            return self.formatter.format(record)\n        return _default_formatter.format(record)\n\n    def emit(self, record: LogRecord):\n        raise NotImplementedError(\n            "emit must be implemented by Handler subclasses")\n\n    def handle(self, record: LogRecord):\n        if self.filter(record):\n            self.emit(record)\n            return True\n        return False\n\n    def flush(self):\n        pass\n\n    def close(self):\n        pass\n\n    def acquire(self):\n        pass\n\n    def release(self):\n        pass\n\n\n_default_formatter = Formatter()\n\n\nclass StreamHandler(Handler):\n    def __init__(self, stream = None):\n        super().__init__(NOTSET)\n        self.stream = stream if stream is not None else sys.stderr\n        self.terminator = "\\n"\n\n    def emit(self, record: LogRecord):\n        msg = self.format(record)\n        self.stream.write(msg + self.terminator)\n        self.flush()\n\n    def flush(self):\n        self.stream.flush()\n\n    def setStream(self, stream=sys.stderr):\n        old = self.stream\n        self.stream = stream\n        return old\n\n\nclass FileHandler(StreamHandler):\n    def __init__(self, filename: str, mode: str = "a",\n                 encoding: str = None, delay: bool = False,\n                 errors: str = None):\n        self.baseFilename = os.path.abspath(filename)\n        self.mode = mode\n        self.encoding = encoding\n        self.delay = delay\n        self._opened = False\n        stream = None\n        if not delay:\n            stream = open(self.baseFilename, mode)\n            self._opened = True\n        super().__init__(stream if stream is not None else sys.stderr)\n        if delay:\n            self.stream = None\n\n    def emit(self, record: LogRecord):\n        if not self._opened:\n            self.stream = open(self.baseFilename, self.mode)\n            self._opened = True\n        msg = self.format(record)\n        self.stream.write(msg + self.terminator)\n        self.flush()\n\n    def flush(self):\n        if self._opened:\n            self.stream.flush()\n\n    def close(self):\n        if self._opened:\n            self.stream.close()\n            self._opened = False\n\n\nclass NullHandler(Handler):\n    def __init__(self, level: int = NOTSET):\n        super().__init__(level)\n\n    def emit(self, record: LogRecord):\n        pass\n\n    def handle(self, record: LogRecord):\n        return True\n\n\nclass Logger:\n    def __init__(self, name: str, level: int = NOTSET):\n        self.name = name\n        self.level = level\n        self.parent: Logger = None\n        self.propagate = True\n        self.handlers: list[Handler] = []\n        self.disabled = False\n        self.filters: list[Filter] = []\n\n    def setLevel(self, level: int):\n        self.level = level\n\n    def getEffectiveLevel(self):\n        logger: Logger = self\n        while logger is not None:\n            if logger.level != NOTSET:\n                return logger.level\n            logger = logger.parent\n        return NOTSET\n\n    def isEnabledFor(self, level: int):\n        if _disable_level >= level:\n            return False\n        return level >= self.getEffectiveLevel()\n\n    def addHandler(self, handler: Handler):\n        if handler not in self.handlers:\n            self.handlers.append(handler)\n\n    def removeHandler(self, handler: Handler):\n        if handler in self.handlers:\n            self.handlers.remove(handler)\n\n    def hasHandlers(self):\n        logger: Logger = self\n        while logger is not None:\n            if logger.handlers:\n                return True\n            if not logger.propagate:\n                return False\n            logger = logger.parent\n        return False\n\n    def addFilter(self, flt: Filter):\n        if flt not in self.filters:\n            self.filters.append(flt)\n\n    def removeFilter(self, flt: Filter):\n        if flt in self.filters:\n            self.filters.remove(flt)\n\n    def filter(self, record: LogRecord):\n        for f in self.filters:\n            if not f.filter(record):\n                return False\n        return True\n\n    def callHandlers(self, record: LogRecord):\n        logger: Logger = self\n        found = 0\n        while logger is not None:\n            for handler in logger.handlers:\n                found += 1\n                if record.levelno >= handler.level:\n                    handler.handle(record)\n            if not logger.propagate:\n                break\n            logger = logger.parent\n        if found == 0 and _last_resort is not None:\n            if record.levelno >= _last_resort.level:\n                _last_resort.handle(record)\n\n    def handle(self, record: LogRecord):\n        if self.filter(record):\n            self.callHandlers(record)\n\n    def makeRecord(self, name: str, level: int, fn: str, lno: int,\n                   msg: str, args: list, exc_info: tuple[str, str, str]):\n        return LogRecord(name, level, fn, lno, msg, args, exc_info)\n\n    def _log(self, level: int, msg: Any, args: list,\n             exc_info: tuple[str, str, str], extra: dict[str, str]):\n        # Format %-args here (record.args is then empty; documented)\n        # so int/float args keep their type for %d/%f.\n        message = str(msg) % tuple(args) if args else str(msg)\n        record = self.makeRecord(self.name, level, "", 0, message, [],\n                                 exc_info)\n        if extra is not None:\n            for key, value in extra.items():\n                if key == "message":\n                    record.message = value\n        self.handle(record)\n\n    def log(self, level: int, msg: Any, *args,\n            exc_info: tuple[str, str, str] = None, stack_info: bool = False,\n            extra: dict[str, str] = None):\n        if self.isEnabledFor(level):\n            self._log(level, msg, list(args), exc_info, extra)\n\n    def debug(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n              stack_info: bool = False, extra: dict[str, str] = None):\n        if self.isEnabledFor(DEBUG):\n            self._log(DEBUG, msg, list(args), exc_info, extra)\n\n    def info(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n             stack_info: bool = False, extra: dict[str, str] = None):\n        if self.isEnabledFor(INFO):\n            self._log(INFO, msg, list(args), exc_info, extra)\n\n    def warning(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n                stack_info: bool = False, extra: dict[str, str] = None):\n        if self.isEnabledFor(WARNING):\n            self._log(WARNING, msg, list(args), exc_info, extra)\n\n    def warn(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n             stack_info: bool = False, extra: dict[str, str] = None):\n        if self.isEnabledFor(WARNING):\n            self._log(WARNING, msg, list(args), exc_info, extra)\n\n    def error(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n              stack_info: bool = False, extra: dict[str, str] = None):\n        if self.isEnabledFor(ERROR):\n            self._log(ERROR, msg, list(args), exc_info, extra)\n\n    def critical(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n                 stack_info: bool = False, extra: dict[str, str] = None):\n        if self.isEnabledFor(CRITICAL):\n            self._log(CRITICAL, msg, list(args), exc_info, extra)\n\n    def exception(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n                  stack_info: bool = False, extra: dict[str, str] = None):\n        if exc_info is None:\n            exc_info = sys.exc_info()\n        if self.isEnabledFor(ERROR):\n            self._log(ERROR, msg, list(args), exc_info, extra)\n\n    def findCaller(self, stack_info: bool = False):\n        # No caller introspection in compiled programs.\n        return ("", 0, "", "")\n\n    def getChild(self, suffix: str):\n        if self.name == "root":\n            return getLogger(suffix)\n        return getLogger(self.name + "." + suffix)\n\n    def __repr__(self):\n        return ("<Logger " + self.name + " ("\n                + getLevelName(self.getEffectiveLevel()) + ")>")\n\n\nclass RootLogger(Logger):\n    def __init__(self, level: int):\n        super().__init__("root", level)\n\n\nclass LoggerAdapter:\n    def __init__(self, logger: Logger, extra: dict[str, str]):\n        self.logger = logger\n        self.extra: dict[str, str] = extra\n\n    def process(self, msg: str, kwargs: dict):\n        return (msg, kwargs)\n\n    def debug(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n              stack_info: bool = False, extra: dict[str, str] = None):\n        if self.logger.isEnabledFor(DEBUG):\n            self.logger._log(DEBUG, msg, list(args), exc_info, extra)\n\n    def info(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n             stack_info: bool = False, extra: dict[str, str] = None):\n        if self.logger.isEnabledFor(INFO):\n            self.logger._log(INFO, msg, list(args), exc_info, extra)\n\n    def warning(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n                stack_info: bool = False, extra: dict[str, str] = None):\n        if self.logger.isEnabledFor(WARNING):\n            self.logger._log(WARNING, msg, list(args), exc_info, extra)\n\n    def error(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n              stack_info: bool = False, extra: dict[str, str] = None):\n        if self.logger.isEnabledFor(ERROR):\n            self.logger._log(ERROR, msg, list(args), exc_info, extra)\n\n    def critical(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n                 stack_info: bool = False, extra: dict[str, str] = None):\n        if self.logger.isEnabledFor(CRITICAL):\n            self.logger._log(CRITICAL, msg, list(args), exc_info, extra)\n\n    def exception(self, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n                  stack_info: bool = False, extra: dict[str, str] = None):\n        if exc_info is None:\n            exc_info = sys.exc_info()\n        if self.logger.isEnabledFor(ERROR):\n            self.logger._log(ERROR, msg, list(args), exc_info, extra)\n\n    def log(self, level: int, msg: Any, *args,\n            exc_info: tuple[str, str, str] = None, stack_info: bool = False,\n            extra: dict[str, str] = None):\n        if self.logger.isEnabledFor(level):\n            self.logger._log(level, msg, list(args), exc_info, extra)\n\n    def isEnabledFor(self, level: int):\n        return self.logger.isEnabledFor(level)\n\n    def getEffectiveLevel(self):\n        return self.logger.getEffectiveLevel()\n\n    def setLevel(self, level: int):\n        self.logger.setLevel(level)\n\n    def hasHandlers(self):\n        return self.logger.hasHandlers()\n\n\n_root = RootLogger(WARNING)\n_loggers: dict[str, Logger] = {"root": _root}\n_disable_level = 0\n_last_resort = StreamHandler(sys.stderr)\n_last_resort.setLevel(WARNING)\n\n\ndef getLogger(name: str = None):\n    global _loggers\n    if name is None or name == "root":\n        return _root\n    if name in _loggers:\n        return _loggers[name]\n    logger = Logger(name)\n    _loggers[name] = logger\n    # parent: nearest existing ancestor, creating placeholders by\n    # linking through intermediate names as they appear\n    parent_name = name.rpartition(".")[0]\n    while parent_name != "" and parent_name not in _loggers:\n        parent_name = parent_name.rpartition(".")[0]\n    if parent_name == "":\n        logger.parent = _root\n    else:\n        logger.parent = _loggers[parent_name]\n    # adopt existing children whose parent was a farther ancestor\n    for other_name, other in _loggers.items():\n        if other_name == name or other_name == "root":\n            continue\n        if other_name.startswith(name + "."):\n            rest = other_name[len(name) + 1:]\n            if "." not in rest:\n                other.parent = logger\n    return logger\n\n\ndef disable(level: int = CRITICAL):\n    global _disable_level\n    _disable_level = level\n\n\ndef basicConfig(filename: str = None, filemode: str = "a",\n                format: str = None, datefmt: str = None,\n                style: str = "%", level: int = -1,\n                stream = None, handlers: list[Handler] = None,\n                force: bool = False, encoding: str = None,\n                errors: str = None):\n    if handlers is not None and (filename is not None\n                                 or stream is not None):\n        raise ValueError("\'stream\' or \'filename\' should not be "\n                         "specified together with \'handlers\'")\n    if len(_root.handlers) > 0 and not force:\n        return\n    if force:\n        for handler in _root.handlers:\n            handler.close()\n        _root.handlers = []\n    if handlers is not None:\n        for handler in handlers:\n            _root.addHandler(handler)\n    elif filename is not None:\n        handler = FileHandler(filename, filemode, encoding)\n        _root.addHandler(handler)\n    elif stream is not None:\n        _root.addHandler(StreamHandler(stream))\n    else:\n        _root.addHandler(StreamHandler(sys.stderr))\n    if format is not None or datefmt is not None:\n        formatter = Formatter(format if format is not None\n                              else BASIC_FORMAT, datefmt, style)\n        for handler in _root.handlers:\n            if handler.formatter is None:\n                handler.setFormatter(formatter)\n    if level >= 0:\n        _root.setLevel(level)\n\n\ndef debug(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n          stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(DEBUG):\n        _root._log(DEBUG, msg, list(args), exc_info, extra)\n\n\ndef info(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n         stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(INFO):\n        _root._log(INFO, msg, list(args), exc_info, extra)\n\n\ndef warning(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n            stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(WARNING):\n        _root._log(WARNING, msg, list(args), exc_info, extra)\n\n\ndef warn(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n         stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(WARNING):\n        _root._log(WARNING, msg, list(args), exc_info, extra)\n\n\ndef error(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n          stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(ERROR):\n        _root._log(ERROR, msg, list(args), exc_info, extra)\n\n\ndef critical(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n             stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(CRITICAL):\n        _root._log(CRITICAL, msg, list(args), exc_info, extra)\n\n\ndef exception(msg: Any, *args, exc_info: tuple[str, str, str] = None,\n              stack_info: bool = False, extra: dict[str, str] = None):\n    if exc_info is None:\n        exc_info = sys.exc_info()\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(ERROR):\n        _root._log(ERROR, msg, list(args), exc_info, extra)\n\n\ndef log(level: int, msg: Any, *args, exc_info: tuple[str, str, str] = None,\n        stack_info: bool = False, extra: dict[str, str] = None):\n    if len(_root.handlers) == 0:\n        basicConfig()\n    if _root.isEnabledFor(level):\n        _root._log(level, msg, list(args), exc_info, extra)\n\n\ndef shutdown():\n    for logger in _loggers.values():\n        for handler in logger.handlers:\n            handler.flush()\n'

_PATHLIB = '# pathlib subset (embedded pyaot shim), POSIX semantics.\n# Limits: Path(*args) arguments must have one static type (all str\n# or all Path); .parts and .parents return lists (CPython: tuple /\n# sequence); iterdir/glob/rglob return sorted lists (CPython:\n# generators, arbitrary order); Path.open() is text mode only\n# (use read_bytes/write_bytes for binary); WindowsPath raises\n# NotImplementedError. open(Path(...)) is not supported by the\n# compiler -- use Path.open()/read_text() or str(path).\nimport os\n\n\ndef _normalize(s: str):\n    # PurePosixPath normalization: collapse redundant separators and\n    # "." components, keep leading "//" (exactly two), keep "..".\n    if s == "":\n        return "."\n    leading = 0\n    while leading < len(s) and s[leading] == "/":\n        leading += 1\n    if leading == 2:\n        prefix = "//"\n    elif leading >= 1:\n        prefix = "/"\n    else:\n        prefix = ""\n    parts: list[str] = []\n    for part in s.split("/"):\n        if part == "" or part == ".":\n            continue\n        parts.append(part)\n    if not parts:\n        return prefix if prefix else "."\n    return prefix + "/".join(parts)\n\n\ndef _join_str(base: str, other: str):\n    if other.startswith("/"):\n        return _normalize(other)\n    if base == ".":\n        return _normalize(other)\n    return _normalize(base + "/" + other)\n\n\ndef _glob_listdir(path: str):\n    try:\n        return os.listdir(path)\n    except OSError:\n        return []\n\n\ndef _glob_match(name: str, pattern: str):\n    # fnmatch-style match for one path segment: *, ?, [seq], [!seq]\n    return _match_here(name, 0, pattern, 0)\n\n\ndef _match_here(name: str, ni: int, pattern: str, pi: int):\n    while pi < len(pattern):\n        pc = pattern[pi]\n        if pc == "*":\n            while pi < len(pattern) and pattern[pi] == "*":\n                pi += 1\n            if pi == len(pattern):\n                return True\n            for k in range(ni, len(name) + 1):\n                if _match_here(name, k, pattern, pi):\n                    return True\n            return False\n        if ni >= len(name):\n            return False\n        if pc == "?":\n            ni += 1\n            pi += 1\n            continue\n        if pc == "[":\n            j = pi + 1\n            negated = False\n            if j < len(pattern) and pattern[j] in "!^":\n                negated = True\n                j += 1\n            matched = False\n            first = True\n            while j < len(pattern) and (pattern[j] != "]" or first):\n                first = False\n                if j + 2 < len(pattern) and pattern[j + 1] == "-" \\\n                        and pattern[j + 2] != "]":\n                    if pattern[j] <= name[ni] <= pattern[j + 2]:\n                        matched = True\n                    j += 3\n                else:\n                    if pattern[j] == name[ni]:\n                        matched = True\n                    j += 1\n            if j >= len(pattern):\n                if name[ni] != "[":\n                    return False\n                ni += 1\n                pi += 1\n                continue\n            if matched == negated:\n                return False\n            ni += 1\n            pi = j + 1\n            continue\n        if name[ni] != pc:\n            return False\n        ni += 1\n        pi += 1\n    return ni == len(name)\n\n\nclass StatResult:\n    def __init__(self, fields: tuple[int, int, int, int, int, int, int, int, int, int], path: str):\n        self.st_mode = fields[0]\n        self.st_ino = fields[1]\n        self.st_dev = fields[2]\n        self.st_nlink = fields[3]\n        self.st_uid = fields[4]\n        self.st_gid = fields[5]\n        self.st_size = fields[6]\n        self.st_atime = os.path.getatime(path)\n        self.st_mtime = os.path.getmtime(path)\n        self.st_ctime = os.path.getctime(path)\n        self.st_atime_ns = int(self.st_atime * 1000000000)\n        self.st_mtime_ns = int(self.st_mtime * 1000000000)\n        self.st_ctime_ns = int(self.st_ctime * 1000000000)\n\n\nclass PurePosixPath:\n    def __init__(self, *args: str):\n        result = ""\n        for arg in args:\n            part = str(arg)\n            if result == "":\n                result = part\n            else:\n                result = _join_str(result, part)\n        self._s = _normalize(result)\n\n    def __str__(self):\n        return self._s\n\n    def __repr__(self):\n        return "PurePosixPath(" + repr(self._s) + ")"\n\n    def __fspath__(self):\n        return self._s\n\n    def as_posix(self):\n        return self._s\n\n    def __eq__(self, other: PurePosixPath):\n        return self._s == other._s\n\n    def __hash__(self):\n        return hash(self._s)\n\n    def __lt__(self, other: PurePosixPath):\n        return self._s < other._s\n\n    def __le__(self, other: PurePosixPath):\n        return self._s <= other._s\n\n    def __gt__(self, other: PurePosixPath):\n        return self._s > other._s\n\n    def __ge__(self, other: PurePosixPath):\n        return self._s >= other._s\n\n    def __truediv__(self, other: str):\n        return PurePosixPath(_join_str(self._s, str(other)))\n\n    def joinpath(self, *args: str):\n        result = self._s\n        for arg in args:\n            result = _join_str(result, str(arg))\n        return PurePosixPath(result)\n\n    @property\n    def anchor(self):\n        if self._s.startswith("//"):\n            return "//"\n        if self._s.startswith("/"):\n            return "/"\n        return ""\n\n    @property\n    def drive(self):\n        return ""\n\n    @property\n    def root(self):\n        return self.anchor\n\n    @property\n    def parts(self):\n        result: list[str] = []\n        anchor = self.anchor\n        rest = self._s[len(anchor):]\n        if anchor != "":\n            result.append(anchor)\n        if rest != "" and rest != ".":\n            for part in rest.split("/"):\n                result.append(part)\n        return result\n\n    @property\n    def name(self):\n        if self._s in ("/", "//", "."):\n            return ""\n        return self._s.rpartition("/")[2]\n\n    @property\n    def suffix(self):\n        name = self.name\n        dot = name.rfind(".")\n        if dot <= 0:\n            return ""\n        return name[dot:]\n\n    @property\n    def suffixes(self):\n        name = self.name\n        result: list[str] = []\n        if name.startswith("."):\n            name = name[1:]\n        if "." not in name:\n            return result\n        for part in name.split(".")[1:]:\n            result.append("." + part)\n        return result\n\n    @property\n    def stem(self):\n        name = self.name\n        suffix = self.suffix\n        if suffix != "":\n            return name[:len(name) - len(suffix)]\n        return name\n\n    @property\n    def parent(self):\n        if self._s in ("/", "//"):\n            return PurePosixPath(self._s)\n        if "/" not in self._s:\n            return PurePosixPath(".")\n        head = self._s.rpartition("/")[0]\n        if head == "":\n            head = "/"\n        return PurePosixPath(head)\n\n    @property\n    def parents(self):\n        result: list = []\n        current = self.parent\n        while True:\n            result.append(current)\n            parent = current.parent\n            if parent._s == current._s:\n                break\n            current = parent\n        return result\n\n    def is_absolute(self):\n        return self._s.startswith("/")\n\n    def with_name(self, name: str):\n        if self.name == "":\n            raise ValueError("PurePosixPath has an empty name")\n        if "/" in name or name in ("", ".", ".."):\n            raise ValueError("Invalid name " + repr(name))\n        parent = self.parent._s\n        if parent == ".":\n            return PurePosixPath(name)\n        return PurePosixPath(_join_str(parent, name))\n\n    def with_stem(self, stem: str):\n        return self.with_name(stem + self.suffix)\n\n    def with_suffix(self, suffix: str):\n        if self.name == "":\n            raise ValueError("PurePosixPath has an empty name")\n        if suffix != "" and (not suffix.startswith(".")\n                             or "/" in suffix):\n            raise ValueError("Invalid suffix " + repr(suffix))\n        return self.with_name(self.stem + suffix)\n\n    def relative_to(self, other: str, walk_up: bool = False):\n        other_s = _normalize(str(other))\n        if self._s == other_s:\n            return PurePosixPath(".")\n        prefix = other_s if other_s.endswith("/") else other_s + "/"\n        if other_s == ".":\n            if self.is_absolute():\n                raise ValueError(repr(self._s)\n                                 + " is not in the subpath of \'.\'")\n            return PurePosixPath(self._s)\n        if self._s.startswith(prefix):\n            return PurePosixPath(self._s[len(prefix):])\n        if walk_up:\n            # count components to walk up from other to common prefix\n            self_parts = self.parts\n            other_parts = PurePosixPath(other_s).parts\n            common = 0\n            while common < len(self_parts) and common < len(other_parts) \\\n                    and self_parts[common] == other_parts[common]:\n                common += 1\n            ups = len(other_parts) - common\n            rest = self_parts[common:]\n            pieces: list[str] = []\n            for _i in range(ups):\n                pieces.append("..")\n            for part in rest:\n                if part not in ("/", "//"):\n                    pieces.append(part)\n            if len(pieces) == 0:\n                return PurePosixPath(".")\n            return PurePosixPath("/".join(pieces))\n        raise ValueError(repr(self._s) + " is not in the subpath of "\n                         + repr(other_s))\n\n    def is_relative_to(self, other: str):\n        try:\n            self.relative_to(other)\n            return True\n        except ValueError:\n            return False\n\n    def match(self, pattern: str):\n        # Match against the rightmost parts, CPython-style for the\n        # common cases (no ** crossing except a leading **/).\n        pat_parts = [p for p in pattern.split("/") if p not in ("", ".")]\n        name_parts = [p for p in self.parts if p not in ("/", "//")]\n        if len(pat_parts) > 0 and pat_parts[0] == "**":\n            pat_parts = pat_parts[1:]\n            if len(pat_parts) == 0:\n                return True\n            for start in range(len(name_parts)):\n                if self._match_parts(name_parts[start:], pat_parts):\n                    return True\n            return False\n        if len(pat_parts) > len(name_parts):\n            return False\n        return self._match_parts(\n            name_parts[len(name_parts) - len(pat_parts):], pat_parts)\n\n    def _match_parts(self, name_parts: list, pat_parts: list):\n        if len(name_parts) != len(pat_parts):\n            return False\n        for name, pattern in zip(name_parts, pat_parts):\n            if not _glob_match(name, pattern):\n                return False\n        return True\n\n\nclass PosixPath(PurePosixPath):\n    def __repr__(self):\n        return "PosixPath(" + repr(self._s) + ")"\n\n    def __truediv__(self, other: str):\n        return PosixPath(_join_str(self._s, str(other)))\n\n    def joinpath(self, *args: str):\n        result = self._s\n        for arg in args:\n            result = _join_str(result, str(arg))\n        return PosixPath(result)\n\n    @property\n    def parent(self):\n        if self._s in ("/", "//"):\n            return PosixPath(self._s)\n        if "/" not in self._s:\n            return PosixPath(".")\n        head = self._s.rpartition("/")[0]\n        if head == "":\n            head = "/"\n        return PosixPath(head)\n\n    @property\n    def parents(self):\n        result: list = []\n        current = self.parent\n        while True:\n            result.append(current)\n            parent = current.parent\n            if parent._s == current._s:\n                break\n            current = parent\n        return result\n\n    def with_name(self, name: str):\n        if self.name == "":\n            raise ValueError("PosixPath has an empty name")\n        if "/" in name or name in ("", ".", ".."):\n            raise ValueError("Invalid name " + repr(name))\n        parent = self.parent._s\n        if parent == ".":\n            return PosixPath(name)\n        return PosixPath(_join_str(parent, name))\n\n    def with_stem(self, stem: str):\n        return self.with_name(stem + self.suffix)\n\n    def with_suffix(self, suffix: str):\n        if self.name == "":\n            raise ValueError("PosixPath has an empty name")\n        if suffix != "" and (not suffix.startswith(".")\n                             or "/" in suffix):\n            raise ValueError("Invalid suffix " + repr(suffix))\n        return self.with_name(self.stem + suffix)\n\n    def relative_to(self, other: str, walk_up: bool = False):\n        result = PurePosixPath(self._s).relative_to(other, walk_up)\n        return PosixPath(result._s)\n\n    @classmethod\n    def cwd(cls):\n        return PosixPath(os.getcwd())\n\n    @classmethod\n    def home(cls):\n        return PosixPath(os.path.expanduser("~"))\n\n    def exists(self):\n        return os.path.exists(self._s)\n\n    def is_file(self):\n        return os.path.isfile(self._s)\n\n    def is_dir(self):\n        return os.path.isdir(self._s)\n\n    def is_symlink(self):\n        return os.path.islink(self._s)\n\n    def is_mount(self):\n        return self._s == "/" or self._s == "//"\n\n    def stat(self):\n        return StatResult(os.stat(self._s), self._s)\n\n    def lstat(self):\n        return StatResult(os.lstat(self._s), self._s)\n\n    def open(self, mode: str = "r", buffering: int = -1,\n             encoding: str = None, errors: str = None,\n             newline: str = None):\n        # Text mode only (documented); binary via read/write_bytes.\n        if "b" in mode:\n            raise ValueError(\n                "pyaot: Path.open() binary mode is not supported; "\n                "use read_bytes()/write_bytes()")\n        return open(self._s, mode)\n\n    def read_text(self, encoding: str = None, errors: str = None,\n                  newline: str = None):\n        f = open(self._s, "r")\n        data = f.read()\n        f.close()\n        return data\n\n    def write_text(self, data: str, encoding: str = None,\n                   errors: str = None, newline: str = None):\n        f = open(self._s, "w")\n        f.write(data)\n        f.close()\n        return len(data)\n\n    def read_bytes(self):\n        f = open(self._s, "rb")\n        data = f.read()\n        f.close()\n        return data\n\n    def write_bytes(self, data: bytes):\n        f = open(self._s, "wb")\n        f.write(data)\n        f.close()\n        return len(data)\n\n    def mkdir(self, mode: int = 511, parents: bool = False,\n              exist_ok: bool = False):\n        if parents:\n            os.makedirs(self._s, exist_ok=exist_ok)\n        elif exist_ok and os.path.isdir(self._s):\n            pass\n        else:\n            os.mkdir(self._s)\n\n    def touch(self, mode: int = 438, exist_ok: bool = True):\n        if os.path.exists(self._s):\n            if not exist_ok:\n                raise FileExistsError(\n                    "[Errno 17] File exists: " + repr(self._s))\n            os.utime(self._s)\n        else:\n            f = open(self._s, "a")\n            f.close()\n\n    def unlink(self, missing_ok: bool = False):\n        if missing_ok and not os.path.exists(self._s) \\\n                and not os.path.islink(self._s):\n            return\n        os.unlink(self._s)\n\n    def rmdir(self):\n        os.rmdir(self._s)\n\n    def rename(self, target: str):\n        os.rename(self._s, str(target))\n        return PosixPath(str(target))\n\n    def replace(self, target: str):\n        os.replace(self._s, str(target))\n        return PosixPath(str(target))\n\n    def symlink_to(self, target: str, target_is_directory: bool = False):\n        os.symlink(str(target), self._s)\n\n    def readlink(self):\n        return PosixPath(os.readlink(self._s))\n\n    def resolve(self, strict: bool = False):\n        if strict and not os.path.exists(self._s):\n            raise FileNotFoundError(\n                "[Errno 2] No such file or directory: " + repr(self._s))\n        return PosixPath(os.path.realpath(self._s))\n\n    def absolute(self):\n        if self.is_absolute():\n            return PosixPath(self._s)\n        return PosixPath(os.getcwd() + "/" + self._s)\n\n    def expanduser(self):\n        return PosixPath(os.path.expanduser(self._s))\n\n    def samefile(self, other: str):\n        mine = os.stat(self._s)\n        theirs = os.stat(str(other))\n        return mine[1] == theirs[1] and mine[2] == theirs[2]\n\n    def chmod(self, mode: int):\n        os.chmod(self._s, mode)\n\n    def iterdir(self):\n        result: list[PosixPath] = []\n        for name in os.listdir(self._s):\n            result.append(PosixPath(_join_str(self._s, name)))\n        result.sort(key=lambda p: p._s)\n        return result\n\n    def glob(self, pattern: str):\n        result: list[PosixPath] = []\n        self._glob_into(pattern.split("/"), self._s, result)\n        result.sort(key=lambda p: p._s)\n        return result\n\n    def rglob(self, pattern: str):\n        return self.glob("**/" + pattern)\n\n    def _glob_into(self, segments: list[str], base: str, result: list[PosixPath]):\n        if not segments:\n            result.append(PosixPath(base))\n            return\n        segment = segments[0]\n        rest = segments[1:]\n        if segment == "**":\n            # zero directories\n            self._glob_into(rest, base, result)\n            # one or more directories\n            if os.path.isdir(base):\n                for name in _glob_listdir(base):\n                    child = _join_str(base, name)\n                    if os.path.isdir(child) and not os.path.islink(child):\n                        self._glob_into(segments, child, result)\n            return\n        if "*" in segment or "?" in segment or "[" in segment:\n            if not os.path.isdir(base):\n                return\n            for name in _glob_listdir(base):\n                if _glob_match(name, segment):\n                    child = _join_str(base, name)\n                    if rest:\n                        if os.path.isdir(child):\n                            self._glob_into(rest, child, result)\n                    else:\n                        result.append(PosixPath(child))\n            return\n        child = _join_str(base, segment)\n        if rest:\n            if os.path.isdir(child):\n                self._glob_into(rest, child, result)\n        elif os.path.exists(child) or os.path.islink(child):\n            result.append(PosixPath(child))\n\n\nclass Path(PosixPath):\n    pass\n\n\nclass PurePath(PurePosixPath):\n    pass\n\n\nclass PureWindowsPath:\n    def __init__(self, *args: str):\n        raise NotImplementedError(\n            "pyaot: pathlib Windows paths are not supported "\n            "(POSIX only)")\n\n\nclass WindowsPath:\n    def __init__(self, *args: str):\n        raise NotImplementedError(\n            "pyaot: pathlib Windows paths are not supported "\n            "(POSIX only)")\n'

_DATETIME = '# datetime subset (embedded pyaot shim).\n# Supported: timedelta, date, time, datetime, tzinfo, timezone\n# (fixed offset), arithmetic, comparisons, isoformat/fromisoformat,\n# strftime (via time shim), timestamp/fromtimestamp, now/today/\n# utcnow, astimezone for fixed-offset tzinfo.\n# Limits: strptime supports %Y %m %d %H %M %S %f %z %Z %j %p %I\n# %a %A %b %B %% only; no zoneinfo/DST rules (astimezone() with no\n# argument uses the local offset from time.localtime); fold is\n# stored but does not affect conversions.\nimport time as _time\n\nMINYEAR = 1\nMAXYEAR = 9999\n\n\ndef _is_leap(year: int):\n    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)\n\n\ndef _days_in_month(year: int, month: int):\n    if month == 2:\n        return 29 if _is_leap(year) else 28\n    if month in (4, 6, 9, 11):\n        return 30\n    return 31\n\n\ndef _days_before_year(year: int):\n    y = year - 1\n    return y * 365 + y // 4 - y // 100 + y // 400\n\n\ndef _days_before_month(year: int, month: int):\n    total = 0\n    m = 1\n    while m < month:\n        total += _days_in_month(year, m)\n        m += 1\n    return total\n\n\ndef _ymd_to_ordinal(year: int, month: int, day: int):\n    return (_days_before_year(year) + _days_before_month(year, month)\n            + day)\n\n\ndef _ordinal_to_ymd(ordinal: int):\n    # ordinal 1 = 0001-01-01\n    year = (ordinal - 1) // 366 + 1\n    while _days_before_year(year + 1) < ordinal:\n        year += 1\n    while _days_before_year(year) >= ordinal:\n        year -= 1\n    day_of_year = ordinal - _days_before_year(year)\n    month = 1\n    while day_of_year > _days_in_month(year, month):\n        day_of_year -= _days_in_month(year, month)\n        month += 1\n    return (year, month, day_of_year)\n\n\ndef _check_date(year: int, month: int, day: int):\n    if not 1 <= year <= 9999:\n        raise ValueError("year " + str(year) + " is out of range")\n    if not 1 <= month <= 12:\n        raise ValueError("month must be in 1..12")\n    if not 1 <= day <= _days_in_month(year, month):\n        raise ValueError("day is out of range for month")\n\n\ndef _check_time(hour: int, minute: int, second: int, microsecond: int):\n    if not 0 <= hour <= 23:\n        raise ValueError("hour must be in 0..23")\n    if not 0 <= minute <= 59:\n        raise ValueError("minute must be in 0..59")\n    if not 0 <= second <= 59:\n        raise ValueError("second must be in 0..59")\n    if not 0 <= microsecond <= 999999:\n        raise ValueError("microsecond must be in 0..999999")\n\n\ndef _format_offset(offset_seconds: int):\n    sign = "+" if offset_seconds >= 0 else "-"\n    total = abs(offset_seconds)\n    hours = total // 3600\n    minutes = (total % 3600) // 60\n    seconds = total % 60\n    result = sign + "%02d:%02d" % (hours, minutes)\n    if seconds:\n        result += ":%02d" % seconds\n    return result\n\n\nclass tzinfo:\n    def utcoffset(self, dt):\n        return None\n\n    def dst(self, dt):\n        return None\n\n    def tzname(self, dt):\n        return None\n\n    def fromutc(self, dt):\n        raise NotImplementedError(\n            "tzinfo.fromutc() must be overridden")\n\n\nclass timedelta:\n    def __init__(self, days: float = 0, seconds: float = 0,\n                 microseconds: float = 0, milliseconds: float = 0,\n                 minutes: float = 0, hours: float = 0,\n                 weeks: float = 0):\n        # Split whole days first so timedelta.max/min do not\n        # overflow 64-bit microseconds.\n        day_float = days + weeks * 7\n        whole_days = int(day_float)\n        frac_seconds = (day_float - whole_days) * 86400\n        total_us = int(round(\n            (frac_seconds + hours * 3600 + minutes * 60 + seconds)\n            * 1000000 + milliseconds * 1000 + microseconds))\n        day_us = 86400 * 1000000\n        extra_days = total_us // day_us\n        remainder = total_us - extra_days * day_us\n        self._days = whole_days + extra_days\n        self._seconds = remainder // 1000000\n        self._microseconds = remainder % 1000000\n        if not -999999999 <= self._days <= 999999999:\n            raise OverflowError(\n                "days=" + str(self._days)\n                + "; must have magnitude <= 999999999")\n\n    @property\n    def days(self):\n        return self._days\n\n    @property\n    def seconds(self):\n        return self._seconds\n\n    @property\n    def microseconds(self):\n        return self._microseconds\n\n    def total_seconds(self):\n        return ((self._days * 86400 + self._seconds)\n                + self._microseconds / 1000000.0)\n\n    def _total_us(self):\n        return ((self._days * 86400 + self._seconds) * 1000000\n                + self._microseconds)\n\n    def __add__(self, other: timedelta):\n        return timedelta(microseconds=self._total_us()\n                         + other._total_us())\n\n    def __sub__(self, other: timedelta):\n        return timedelta(microseconds=self._total_us()\n                         - other._total_us())\n\n    def __mul__(self, other: float):\n        return timedelta(microseconds=int(round(\n            self._total_us() * other)))\n\n    def __rmul__(self, other: float):\n        return timedelta(microseconds=int(round(\n            self._total_us() * other)))\n\n    def __truediv__(self, other: float):\n        return timedelta(microseconds=int(round(\n            self._total_us() / other)))\n\n    def __truediv_timedelta(self, other: timedelta):\n        return self._total_us() / other._total_us()\n\n    def __floordiv__(self, other: timedelta):\n        return self._total_us() // other._total_us()\n\n    def __mod__(self, other: timedelta):\n        return timedelta(microseconds=self._total_us()\n                         % other._total_us())\n\n    def __neg__(self):\n        return timedelta(microseconds=-self._total_us())\n\n    def __pos__(self):\n        return timedelta(microseconds=self._total_us())\n\n    def __abs__(self):\n        return timedelta(microseconds=abs(self._total_us()))\n\n    def __bool__(self):\n        return self._days != 0 or self._seconds != 0 \\\n            or self._microseconds != 0\n\n    def _cmp(self, other: timedelta):\n        if self._days != other._days:\n            return -1 if self._days < other._days else 1\n        if self._seconds != other._seconds:\n            return -1 if self._seconds < other._seconds else 1\n        if self._microseconds != other._microseconds:\n            return -1 if self._microseconds < other._microseconds else 1\n        return 0\n\n    def __eq__(self, other: timedelta):\n        return self._cmp(other) == 0\n\n    def __lt__(self, other: timedelta):\n        return self._cmp(other) < 0\n\n    def __le__(self, other: timedelta):\n        return self._cmp(other) <= 0\n\n    def __gt__(self, other: timedelta):\n        return self._cmp(other) > 0\n\n    def __ge__(self, other: timedelta):\n        return self._cmp(other) >= 0\n\n    def __hash__(self):\n        return hash((self._days, self._seconds, self._microseconds))\n\n    def __str__(self):\n        hours = self._seconds // 3600\n        minutes = (self._seconds % 3600) // 60\n        seconds = self._seconds % 60\n        result = ""\n        if self._days:\n            result += str(self._days) + " day"\n            if abs(self._days) != 1:\n                result += "s"\n            result += ", "\n        result += str(hours) + ":%02d:%02d" % (minutes, seconds)\n        if self._microseconds:\n            result += ".%06d" % self._microseconds\n        return result\n\n    def __repr__(self):\n        parts: list[str] = []\n        if self._days:\n            parts.append("days=" + str(self._days))\n        if self._seconds:\n            parts.append("seconds=" + str(self._seconds))\n        if self._microseconds:\n            parts.append("microseconds=" + str(self._microseconds))\n        if not parts:\n            parts.append("0")\n        return "datetime.timedelta(" + ", ".join(parts) + ")"\n\n\ntimedelta.min = timedelta(days=-999999999)\ntimedelta.max = timedelta(days=999999999, hours=23, minutes=59,\n                          seconds=59, microseconds=999999)\ntimedelta.resolution = timedelta(microseconds=1)\n\n\nclass timezone(tzinfo):\n    def __init__(self, offset: timedelta, name: str = None):\n        total = offset.total_seconds()\n        if not -86400 < total < 86400:\n            raise ValueError(\n                "offset must be a timedelta strictly between "\n                "-timedelta(hours=24) and timedelta(hours=24).")\n        self._offset = offset\n        self._name = name\n\n    def utcoffset(self, dt):\n        return self._offset\n\n    def dst(self, dt):\n        return None\n\n    def tzname(self, dt):\n        if self._name is not None:\n            return self._name\n        offset_seconds = int(self._offset.total_seconds())\n        if offset_seconds == 0:\n            return "UTC"\n        return "UTC" + _format_offset(offset_seconds)\n\n    def fromutc(self, dt: datetime):\n        return dt + self._offset\n\n    def __str__(self):\n        return self.tzname(None)\n\n    def __eq__(self, other: timezone):\n        return self._offset == other._offset\n\n    def __hash__(self):\n        return hash(self._offset)\n\n    def __repr__(self):\n        if self._offset.total_seconds() == 0:\n            return "datetime.timezone.utc"\n        return ("datetime.timezone(" + repr(self._offset) + ")")\n\n\ntimezone.utc = timezone(timedelta(0))\n\n\nclass IsoCalendarDate:\n    def __init__(self, year: int, week: int, weekday: int):\n        self.year = year\n        self.week = week\n        self.weekday = weekday\n\n    def __getitem__(self, index: int):\n        return [self.year, self.week, self.weekday][index]\n\n    def __len__(self):\n        return 3\n\n    def __eq__(self, other: IsoCalendarDate):\n        return (self.year == other.year and self.week == other.week\n                and self.weekday == other.weekday)\n\n    def __repr__(self):\n        return ("datetime.IsoCalendarDate(year=" + str(self.year)\n                + ", week=" + str(self.week)\n                + ", weekday=" + str(self.weekday) + ")")\n\n\nclass date:\n    def __init__(self, year: int, month: int, day: int):\n        _check_date(year, month, day)\n        self._year = year\n        self._month = month\n        self._day = day\n\n    @property\n    def year(self):\n        return self._year\n\n    @property\n    def month(self):\n        return self._month\n\n    @property\n    def day(self):\n        return self._day\n\n    @classmethod\n    def today(cls):\n        parts = _time.localtime()\n        return date(parts[0], parts[1], parts[2])\n\n    @classmethod\n    def fromtimestamp(cls, timestamp: float):\n        parts = _time.localtime(timestamp)\n        return date(parts[0], parts[1], parts[2])\n\n    @classmethod\n    def fromordinal(cls, ordinal: int):\n        if not 1 <= ordinal <= 3652059:\n            raise ValueError("ordinal must be >= 1")\n        year, month, day = _ordinal_to_ymd(ordinal)\n        return date(year, month, day)\n\n    @classmethod\n    def fromisoformat(cls, date_string: str):\n        text = date_string.strip()\n        if len(text) == 8 and text.isdigit():\n            return date(int(text[0:4]), int(text[4:6]), int(text[6:8]))\n        parts = text.split("-")\n        if len(parts) != 3:\n            raise ValueError("Invalid isoformat string: "\n                             + repr(date_string))\n        return date(int(parts[0]), int(parts[1]), int(parts[2]))\n\n    def toordinal(self):\n        return _ymd_to_ordinal(self._year, self._month, self._day)\n\n    def weekday(self):\n        return (self.toordinal() - 1) % 7\n\n    def isoweekday(self):\n        return self.weekday() + 1\n\n    def isocalendar(self):\n        # ISO year/week/day via the Thursday rule\n        ordinal = self.toordinal()\n        thursday = ordinal + (3 - self.weekday())\n        iso_year = _ordinal_to_ymd(thursday)[0]\n        jan1 = _ymd_to_ordinal(iso_year, 1, 1)\n        week = (thursday - jan1) // 7 + 1\n        return IsoCalendarDate(iso_year, week, self.isoweekday())\n\n    def isoformat(self):\n        return "%04d-%02d-%02d" % (self._year, self._month, self._day)\n\n    def __str__(self):\n        return self.isoformat()\n\n    def __repr__(self):\n        return ("datetime.date(" + str(self._year) + ", "\n                + str(self._month) + ", " + str(self._day) + ")")\n\n    def ctime(self):\n        return _time.asctime(self.timetuple())\n\n    def timetuple(self):\n        return (self._year, self._month, self._day, 0, 0, 0,\n                self.weekday(),\n                self.toordinal() - _days_before_year(self._year), -1)\n\n    def strftime(self, format: str):\n        return _time.strftime(format, self.timetuple())\n\n    def replace(self, year: int = -1, month: int = -1, day: int = -1):\n        return date(self._year if year < 0 else year,\n                    self._month if month < 0 else month,\n                    self._day if day < 0 else day)\n\n    def __add__(self, other: timedelta):\n        return date.fromordinal(self.toordinal() + other.days)\n\n    def __sub__(self, other: timedelta):\n        return date.fromordinal(self.toordinal() - other.days)\n\n    def __sub_date(self, other: date):\n        return timedelta(days=self.toordinal() - other.toordinal())\n\n    def __sub_datetime(self, other):\n        raise TypeError(\n            "unsupported operand type(s) for -: \'datetime.date\' "\n            "and \'datetime.datetime\'")\n\n    def __eq__(self, other: date):\n        return self.toordinal() == other.toordinal()\n\n    def __lt__(self, other: date):\n        return self.toordinal() < other.toordinal()\n\n    def __le__(self, other: date):\n        return self.toordinal() <= other.toordinal()\n\n    def __gt__(self, other: date):\n        return self.toordinal() > other.toordinal()\n\n    def __ge__(self, other: date):\n        return self.toordinal() >= other.toordinal()\n\n    def __hash__(self):\n        return hash(self.toordinal())\n\n\ndate.min = date(1, 1, 1)\ndate.max = date(9999, 12, 31)\ndate.resolution = timedelta(days=1)\n\n\nclass time:\n    def __init__(self, hour: int = 0, minute: int = 0,\n                 second: int = 0, microsecond: int = 0,\n                 tzinfo: timezone = None, fold: int = 0):\n        _check_time(hour, minute, second, microsecond)\n        if fold not in (0, 1):\n            raise ValueError("fold must be either 0 or 1")\n        self._hour = hour\n        self._minute = minute\n        self._second = second\n        self._microsecond = microsecond\n        self._tzinfo = tzinfo\n        self._fold = fold\n\n    @property\n    def hour(self):\n        return self._hour\n\n    @property\n    def minute(self):\n        return self._minute\n\n    @property\n    def second(self):\n        return self._second\n\n    @property\n    def microsecond(self):\n        return self._microsecond\n\n    @property\n    def tzinfo(self):\n        return self._tzinfo\n\n    @property\n    def fold(self):\n        return self._fold\n\n    def utcoffset(self):\n        if self._tzinfo is None:\n            return None\n        return self._tzinfo.utcoffset(None)\n\n    def dst(self):\n        if self._tzinfo is None:\n            return None\n        return self._tzinfo.dst(None)\n\n    def tzname(self):\n        if self._tzinfo is None:\n            return None\n        return self._tzinfo.tzname(None)\n\n    def isoformat(self, timespec: str = "auto"):\n        result = "%02d:%02d:%02d" % (self._hour, self._minute,\n                                     self._second)\n        if timespec == "auto":\n            if self._microsecond:\n                result += ".%06d" % self._microsecond\n        elif timespec == "microseconds":\n            result += ".%06d" % self._microsecond\n        elif timespec == "milliseconds":\n            result += ".%03d" % (self._microsecond // 1000)\n        elif timespec == "seconds":\n            pass\n        elif timespec == "minutes":\n            result = result[:5]\n        elif timespec == "hours":\n            result = result[:2]\n        else:\n            raise ValueError("Unknown timespec value")\n        offset = self.utcoffset()\n        if offset is not None:\n            result += _format_offset(int(offset.total_seconds()))\n        return result\n\n    def __str__(self):\n        return self.isoformat()\n\n    def __repr__(self):\n        parts: list[str] = [str(self._hour), str(self._minute)]\n        if self._second or self._microsecond:\n            parts.append(str(self._second))\n        if self._microsecond:\n            parts.append(str(self._microsecond))\n        result = "datetime.time(" + ", ".join(parts)\n        if self._tzinfo is not None:\n            result += ", tzinfo=" + repr(self._tzinfo)\n        return result + ")"\n\n    def strftime(self, format: str):\n        return time_module_strftime(format, self)\n\n    def replace(self, hour: int = -1, minute: int = -1,\n                second: int = -1, microsecond: int = -1,\n                tzinfo: timezone = None, fold: int = -1):\n        # tzinfo=None keeps the existing tzinfo (documented: cannot\n        # clear tzinfo via replace in this shim)\n        return time(self._hour if hour < 0 else hour,\n                    self._minute if minute < 0 else minute,\n                    self._second if second < 0 else second,\n                    self._microsecond if microsecond < 0 else microsecond,\n                    self._tzinfo if tzinfo is None else tzinfo,\n                    self._fold if fold < 0 else fold)\n\n    @classmethod\n    def fromisoformat(cls, time_string: str):\n        parsed = _parse_iso_time(time_string.strip())\n        return time(parsed[0], parsed[1], parsed[2], parsed[3],\n                    parsed[4])\n\n    def _cmp_key(self):\n        offset = self.utcoffset()\n        base = ((self._hour * 60 + self._minute) * 60 + self._second) \\\n            * 1000000 + self._microsecond\n        if offset is None:\n            return base\n        return base - int(offset.total_seconds()) * 1000000\n\n    def __eq__(self, other: time):\n        return self._cmp_key() == other._cmp_key() \\\n            and (self.utcoffset() is None) == (other.utcoffset() is None)\n\n    def __lt__(self, other: time):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware times")\n        return self._cmp_key() < other._cmp_key()\n\n    def __le__(self, other: time):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware times")\n        return self._cmp_key() <= other._cmp_key()\n\n    def __gt__(self, other: time):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware times")\n        return self._cmp_key() > other._cmp_key()\n\n    def __ge__(self, other: time):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware times")\n        return self._cmp_key() >= other._cmp_key()\n\n    def __hash__(self):\n        return hash(self._cmp_key())\n\n\ntime.min = time(0, 0, 0)\ntime.max = time(23, 59, 59, 999999)\ntime.resolution = timedelta(microseconds=1)\n\n\ndef time_module_strftime(format: str, t: time):\n    parts = (2000, 1, 1, t.hour, t.minute, t.second, 5, 1, -1)\n    return _time.strftime(format, parts)\n\n\ndef _parse_iso_time(text: str):\n    # returns (hour, minute, second, microsecond, tzinfo)\n    tz: timezone = None\n    body = text\n    if body.endswith("Z") or body.endswith("z"):\n        tz = timezone.utc\n        body = body[:-1]\n    else:\n        # offset sign after the time part\n        for i in range(len(body) - 1, 0, -1):\n            if body[i] in "+-":\n                offset_text = body[i:]\n                body = body[:i]\n                sign = 1 if offset_text[0] == "+" else -1\n                digits = offset_text[1:].replace(":", "")\n                if len(digits) == 2:\n                    digits += "00"\n                oh = int(digits[0:2])\n                om = int(digits[2:4]) if len(digits) >= 4 else 0\n                osec = int(digits[4:6]) if len(digits) >= 6 else 0\n                tz = timezone(timedelta(\n                    seconds=sign * (oh * 3600 + om * 60 + osec)))\n                break\n    microsecond = 0\n    if "." in body:\n        body, _sep, frac = body.partition(".")\n        frac = (frac + "000000")[:6]\n        microsecond = int(frac)\n    if ":" in body:\n        fields = body.split(":")\n        hour = int(fields[0])\n        minute = int(fields[1]) if len(fields) > 1 else 0\n        second = int(fields[2]) if len(fields) > 2 else 0\n    else:\n        digits = body\n        hour = int(digits[0:2])\n        minute = int(digits[2:4]) if len(digits) >= 4 else 0\n        second = int(digits[4:6]) if len(digits) >= 6 else 0\n    return (hour, minute, second, microsecond, tz)\n\n\nclass datetime(date):\n    def __init__(self, year: int, month: int, day: int,\n                 hour: int = 0, minute: int = 0, second: int = 0,\n                 microsecond: int = 0, tzinfo: timezone = None,\n                 fold: int = 0):\n        super().__init__(year, month, day)\n        _check_time(hour, minute, second, microsecond)\n        if fold not in (0, 1):\n            raise ValueError("fold must be either 0 or 1")\n        self._hour = hour\n        self._minute = minute\n        self._second = second\n        self._microsecond = microsecond\n        self._tzinfo = tzinfo\n        self._fold = fold\n\n    @property\n    def hour(self):\n        return self._hour\n\n    @property\n    def minute(self):\n        return self._minute\n\n    @property\n    def second(self):\n        return self._second\n\n    @property\n    def microsecond(self):\n        return self._microsecond\n\n    @property\n    def tzinfo(self):\n        return self._tzinfo\n\n    @property\n    def fold(self):\n        return self._fold\n\n    @classmethod\n    def now(cls, tz: timezone = None):\n        stamp = _time.time()\n        if tz is None:\n            parts = _time.localtime(stamp)\n            micro = int((stamp - int(stamp)) * 1000000)\n            return datetime(parts[0], parts[1], parts[2], parts[3],\n                            parts[4], parts[5], micro)\n        return datetime.fromtimestamp(stamp, tz)\n\n    @classmethod\n    def utcnow(cls):\n        parts = _time.gmtime()\n        stamp = _time.time()\n        micro = int((stamp - int(stamp)) * 1000000)\n        return datetime(parts[0], parts[1], parts[2], parts[3],\n                        parts[4], parts[5], micro)\n\n    @classmethod\n    def today(cls):\n        return datetime.now()\n\n    @classmethod\n    def fromtimestamp(cls, timestamp: float, tz: timezone = None):\n        micro = int(round((timestamp - int(timestamp)) * 1000000))\n        if micro == 1000000:\n            timestamp += 1\n            micro = 0\n        if timestamp < 0 and micro:\n            micro = 1000000 - micro\n        if tz is None:\n            parts = _time.localtime(timestamp)\n            return datetime(parts[0], parts[1], parts[2], parts[3],\n                            parts[4], parts[5], micro)\n        offset = int(tz.utcoffset(None).total_seconds())\n        parts = _time.gmtime(timestamp + offset)\n        return datetime(parts[0], parts[1], parts[2], parts[3],\n                        parts[4], parts[5], micro, tz)\n\n    @classmethod\n    def utcfromtimestamp(cls, timestamp: float):\n        return _utcfromtimestamp(timestamp)\n\n    @classmethod\n    def combine(cls, day: date, tm: time, tzinfo: timezone = None):\n        tz = tzinfo if tzinfo is not None else tm.tzinfo\n        return datetime(day.year, day.month, day.day, tm.hour,\n                        tm.minute, tm.second, tm.microsecond, tz,\n                        tm.fold)\n\n    @classmethod\n    def fromisoformat(cls, date_string: str):\n        text = date_string.strip()\n        # split date and time at T or space\n        sep_index = -1\n        for i in range(len(text)):\n            if text[i] in "T ":\n                sep_index = i\n                break\n        if sep_index < 0:\n            d = date.fromisoformat(text)\n            return datetime(d.year, d.month, d.day)\n        d = date.fromisoformat(text[:sep_index])\n        parsed = _parse_iso_time(text[sep_index + 1:])\n        return datetime(d.year, d.month, d.day, parsed[0], parsed[1],\n                        parsed[2], parsed[3], parsed[4])\n\n    @classmethod\n    def strptime(cls, date_string: str, format: str):\n        parts = _time.strptime(date_string, format)\n        return datetime(parts[0], parts[1], parts[2], parts[3],\n                        parts[4], parts[5])\n\n    def date(self):\n        return date(self._year, self._month, self._day)\n\n    def time(self):\n        return time(self._hour, self._minute, self._second,\n                    self._microsecond)\n\n    def timetz(self):\n        return time(self._hour, self._minute, self._second,\n                    self._microsecond, self._tzinfo, self._fold)\n\n    def utcoffset(self):\n        if self._tzinfo is None:\n            return None\n        return self._tzinfo.utcoffset(self)\n\n    def dst(self):\n        if self._tzinfo is None:\n            return None\n        return self._tzinfo.dst(self)\n\n    def tzname(self):\n        if self._tzinfo is None:\n            return None\n        return self._tzinfo.tzname(self)\n\n    def _epoch_seconds(self):\n        days = self.toordinal() - _ymd_to_ordinal(1970, 1, 1)\n        return (days * 86400 + self._hour * 3600 + self._minute * 60\n                + self._second)\n\n    def timestamp(self):\n        offset = self.utcoffset()\n        if offset is not None:\n            return (self._epoch_seconds()\n                    - offset.total_seconds()\n                    + self._microsecond / 1000000.0)\n        # naive: interpret as local time\n        parts = (self._year, self._month, self._day, self._hour,\n                 self._minute, self._second, self.weekday(),\n                 self.toordinal() - _days_before_year(self._year), -1)\n        return _time.mktime(parts) + self._microsecond / 1000000.0\n\n    def astimezone(self, tz: timezone = None):\n        if self._tzinfo is None:\n            stamp = self.timestamp()\n            if tz is None:\n                return datetime.fromtimestamp(stamp).astimezone()\n            return datetime.fromtimestamp(stamp, tz)\n        stamp = self.timestamp()\n        if tz is None:\n            parts = _time.localtime(stamp)\n            # local offset\n            utc_parts = _time.gmtime(stamp)\n            local_epoch = _ymd_to_ordinal(parts[0], parts[1], parts[2])\n            utc_epoch = _ymd_to_ordinal(utc_parts[0], utc_parts[1],\n                                        utc_parts[2])\n            offset_seconds = ((local_epoch - utc_epoch) * 86400\n                              + (parts[3] - utc_parts[3]) * 3600\n                              + (parts[4] - utc_parts[4]) * 60\n                              + (parts[5] - utc_parts[5]))\n            local_tz = timezone(timedelta(seconds=offset_seconds))\n            return datetime(parts[0], parts[1], parts[2], parts[3],\n                            parts[4], parts[5], self._microsecond,\n                            local_tz)\n        return datetime.fromtimestamp(stamp, tz)\n\n    def isoformat(self, sep: str = "T", timespec: str = "auto"):\n        result = self.date().isoformat() + sep + "%02d:%02d:%02d" % (\n            self._hour, self._minute, self._second)\n        if timespec == "auto":\n            if self._microsecond:\n                result += ".%06d" % self._microsecond\n        elif timespec == "microseconds":\n            result += ".%06d" % self._microsecond\n        elif timespec == "milliseconds":\n            result += ".%03d" % (self._microsecond // 1000)\n        elif timespec == "seconds":\n            pass\n        elif timespec == "minutes":\n            result = result[:len(result) - 3]\n        elif timespec == "hours":\n            result = result[:len(result) - 6]\n        else:\n            raise ValueError("Unknown timespec value")\n        offset = self.utcoffset()\n        if offset is not None:\n            result += _format_offset(int(offset.total_seconds()))\n        return result\n\n    def __str__(self):\n        return self.isoformat(sep=" ")\n\n    def __repr__(self):\n        parts: list[str] = [str(self._year), str(self._month),\n                            str(self._day)]\n        if self._hour or self._minute or self._second \\\n                or self._microsecond:\n            parts.append(str(self._hour))\n            parts.append(str(self._minute))\n            if self._second or self._microsecond:\n                parts.append(str(self._second))\n            if self._microsecond:\n                parts.append(str(self._microsecond))\n        result = "datetime.datetime(" + ", ".join(parts)\n        if self._tzinfo is not None:\n            result += ", tzinfo=" + repr(self._tzinfo)\n        return result + ")"\n\n    def ctime(self):\n        return _time.asctime(self.timetuple())\n\n    def timetuple(self):\n        offset = self.utcoffset()\n        dst = -1\n        if offset is not None:\n            dst = 0\n        return (self._year, self._month, self._day, self._hour,\n                self._minute, self._second, self.weekday(),\n                self.toordinal() - _days_before_year(self._year), dst)\n\n    def utctimetuple(self):\n        if self._tzinfo is None:\n            return self.timetuple()\n        utc = self.astimezone(timezone.utc)\n        return (utc.year, utc.month, utc.day, utc.hour, utc.minute,\n                utc.second, utc.weekday(),\n                utc.toordinal() - _days_before_year(utc.year), 0)\n\n    def strftime(self, format: str):\n        result = _time.strftime(format, self.timetuple())\n        # %z / %Z for aware datetimes (time shim leaves them empty\n        # or local); patch them here.\n        offset = self.utcoffset()\n        if "%z" in format:\n            if offset is None:\n                ztext = ""\n            else:\n                total = int(offset.total_seconds())\n                sign = "+" if total >= 0 else "-"\n                total = abs(total)\n                ztext = sign + "%02d%02d" % (total // 3600,\n                                             (total % 3600) // 60)\n            result = result.replace("%z", ztext)\n        if "%Z" in format:\n            name = self.tzname()\n            result = result.replace("%Z", name if name else "")\n        if "%f" in format:\n            result = result.replace("%f", "%06d" % self._microsecond)\n        return result\n\n    def replace(self, year: int = -1, month: int = -1, day: int = -1,\n                hour: int = -1, minute: int = -1, second: int = -1,\n                microsecond: int = -1, tzinfo: timezone = None,\n                fold: int = -1):\n        # tzinfo=None keeps existing tzinfo (documented limitation)\n        return datetime(\n            self._year if year < 0 else year,\n            self._month if month < 0 else month,\n            self._day if day < 0 else day,\n            self._hour if hour < 0 else hour,\n            self._minute if minute < 0 else minute,\n            self._second if second < 0 else second,\n            self._microsecond if microsecond < 0 else microsecond,\n            self._tzinfo if tzinfo is None else tzinfo,\n            self._fold if fold < 0 else fold)\n\n    def _total_us(self):\n        return (self.toordinal() * 86400 * 1000000\n                + ((self._hour * 60 + self._minute) * 60 + self._second)\n                * 1000000 + self._microsecond)\n\n    def __add__(self, other: timedelta):\n        total = self._total_us() + other._total_us()\n        return _datetime_from_us(total, self._tzinfo)\n\n    def __sub__(self, other: timedelta):\n        return _datetime_from_us(self._total_us() - other._total_us(),\n                                 self._tzinfo)\n\n    def __sub_datetime(self, other: datetime):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t subtract offset-naive and "\n                            "offset-aware datetimes")\n        return timedelta(microseconds=self._cmp_us() - other._cmp_us())\n\n    def __sub_date(self, other: date):\n        raise TypeError(\n            "unsupported operand type(s) for -: \'datetime.datetime\' "\n            "and \'datetime.date\'")\n\n    def __eq__(self, other: datetime):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            return False\n        return self._cmp_us() == other._cmp_us()\n\n    def _cmp_us(self):\n        offset = self.utcoffset()\n        total = self._total_us()\n        if offset is not None:\n            total -= int(offset.total_seconds()) * 1000000\n        return total\n\n    def __lt__(self, other: datetime):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware datetimes")\n        return self._cmp_us() < other._cmp_us()\n\n    def __le__(self, other: datetime):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware datetimes")\n        return self._cmp_us() <= other._cmp_us()\n\n    def __gt__(self, other: datetime):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware datetimes")\n        return self._cmp_us() > other._cmp_us()\n\n    def __ge__(self, other: datetime):\n        if (self.utcoffset() is None) != (other.utcoffset() is None):\n            raise TypeError("can\'t compare offset-naive and "\n                            "offset-aware datetimes")\n        return self._cmp_us() >= other._cmp_us()\n\n    def __hash__(self):\n        return hash(self._cmp_us())\n\n\ndef _utcfromtimestamp(timestamp: float):\n    parts = _time.gmtime(timestamp)\n    micro = int(round((timestamp - int(timestamp)) * 1000000))\n    if timestamp < 0 and micro:\n        micro = 1000000 - micro\n    return datetime(parts[0], parts[1], parts[2], parts[3], parts[4],\n                    parts[5], micro)\n\n\ndef _datetime_from_us(total_us: int, tz: timezone):\n    day_us = 86400 * 1000000\n    ordinal = total_us // day_us\n    remainder = total_us - ordinal * day_us\n    year, month, day = _ordinal_to_ymd(ordinal)\n    seconds = remainder // 1000000\n    micro = remainder % 1000000\n    return datetime(year, month, day, seconds // 3600,\n                    (seconds % 3600) // 60, seconds % 60, micro, tz)\n\n\ndatetime.min = datetime(1, 1, 1)\ndatetime.max = datetime(9999, 12, 31, 23, 59, 59, 999999)\ndatetime.resolution = timedelta(microseconds=1)\n'

_ARGPARSE = '# argparse subset (embedded pyaot shim).\n# Supported: ArgumentParser(prog, description, epilog),\n# add_argument with action store/store_true/store_false/store_const/\n# append/count, default, type=int/float/str, choices, required,\n# help, dest, nargs (? * + or int), const, metavar; positionals;\n# add_subparsers/add_parser; parse_args(list or sys.argv);\n# format_help/print_help (approximate layout).\n# Limits (documented deviations): Namespace values are all str\n# (store_true -> "1"/"" so truthiness works; type=int values are\n# decimal strings -- wrap with int()); default values must be str\n# (or bool/int converted via str()); help layout approximates\n# CPython; formatter_class is accepted and ignored.\nimport os\nimport sys\n\n\nclass Namespace:\n    def __init__(self, **kwargs: str):\n        self._values: dict[str, str] = {}\n        for key, value in kwargs.items():\n            self._values[key] = value\n\n    def __getattr__(self, name: str):\n        if name in self._values:\n            return self._values[name]\n        raise AttributeError(\n            "\'Namespace\' object has no attribute " + repr(name))\n\n    def __eq__(self, other: Namespace):\n        return self._values == other._values\n\n    def __repr__(self):\n        parts: list[str] = []\n        for key in sorted(self._values.keys()):\n            parts.append(key + "=" + repr(self._values[key]))\n        return "Namespace(" + ", ".join(parts) + ")"\n\n    def _set(self, name: str, value: str):\n        self._values[name] = value\n\n    def _get(self, name: str, default: str = ""):\n        return self._values.get(name, default)\n\n\nclass _Argument:\n    def __init__(self, names: list[str], dest: str, action: str,\n                 default: str, type_name: str, choices: list[str],\n                 required: bool, help_text: str, nargs: str,\n                 const: str, metavar: str):\n        self.names = names\n        self.dest = dest\n        self.action = action\n        self.default = default\n        self.type_name = type_name\n        self.choices = choices\n        self.required = required\n        self.help_text = help_text\n        self.nargs = nargs\n        self.const = const\n        self.metavar = metavar\n\n    def is_optional(self):\n        return len(self.names) > 0 and self.names[0].startswith("-")\n\n    def display(self):\n        if self.metavar:\n            return self.metavar\n        return self.dest.upper()\n\n\nclass ArgumentParser:\n    def __init__(self, prog: str = None, usage: str = None,\n                 description: str = None, epilog: str = None,\n                 parents: list = None, formatter_class=None,\n                 prefix_chars: str = "-", fromfile_prefix_chars: str = None,\n                 argument_default: str = None, conflict_handler: str = "error",\n                 add_help: bool = True, allow_abbrev: bool = True,\n                 exit_on_error: bool = True):\n        if prog is None:\n            argv = sys.argv\n            prog = os.path.basename(argv[0]) if argv else "prog"\n        self.prog = prog\n        self.usage = usage\n        self.description = description\n        self.epilog = epilog\n        self.add_help = add_help\n        self.exit_on_error = exit_on_error\n        self._arguments: list[_Argument] = []\n        self._subparsers: dict[str, ArgumentParser] = {}\n        self._sub_dest = ""\n        self._sub_required = False\n\n    def add_argument(self, *names: str, action: str = None,\n                     nargs: str = None, const: str = None, default: str = None,\n                     type=None, choices: list[str] = None,\n                     required: bool = False, help: str = None,\n                     metavar: str = None, dest: str = None):\n        if not names:\n            raise TypeError("add_argument() requires at least one name")\n        name_list: list[str] = list(names)\n        if dest is None:\n            long_names = [n for n in name_list if n.startswith("--")]\n            if long_names:\n                dest = long_names[0][2:].replace("-", "_")\n            elif name_list[0].startswith("-"):\n                dest = name_list[0].lstrip("-").replace("-", "_")\n            else:\n                dest = name_list[0]\n        if action is None:\n            action = "store"\n        if action not in ("store", "store_true", "store_false",\n                          "store_const", "append", "count", "help",\n                          "version"):\n            raise ValueError("unknown action " + repr(action))\n        type_name = "str"\n        if type is not None:\n            type_name = type.__name__\n            if type_name not in ("int", "float", "str"):\n                raise ValueError(\n                    "pyaot: argparse type= only supports int/float/str")\n        nargs_text = ""\n        if nargs is not None:\n            nargs_text = str(nargs)\n        default_text: str = None\n        if default is not None:\n            if action in ("store_true", "store_false"):\n                default_text = "1" if default in ("1", "True", "true") else ""\n            else:\n                default_text = str(default)\n        elif action == "store_true":\n            default_text = ""\n        elif action == "store_false":\n            default_text = "1"\n        elif action == "count":\n            default_text = "0"\n        elif action == "append":\n            default_text = ""\n        choice_list: list[str] = []\n        if choices is not None:\n            for choice in choices:\n                choice_list.append(str(choice))\n        argument = _Argument(\n            name_list, dest, action, default_text, type_name,\n            choice_list, required, help if help is not None else "",\n            nargs_text, const if const is not None else "",\n            metavar if metavar is not None else "")\n        self._arguments.append(argument)\n        return argument\n\n    def add_subparsers(self, dest: str = None, required: bool = False,\n                       help: str = None, metavar: str = None):\n        self._sub_dest = dest if dest is not None else ""\n        self._sub_required = required\n        return self\n\n    def add_parser(self, name: str, help: str = None,\n                   description: str = None, epilog: str = None,\n                   formatter_class=None):\n        parser = ArgumentParser(prog=self.prog + " " + name,\n                                description=description,\n                                epilog=epilog)\n        self._subparsers[name] = parser\n        return parser\n\n    def _find_optional(self, token: str):\n        name = token.split("=")[0]\n        for argument in self._arguments:\n            if argument.is_optional() and name in argument.names:\n                return argument\n        return None\n\n    def error(self, message: str):\n        sys.stderr.write(self.format_usage())\n        sys.stderr.write(self.prog + ": error: " + message + "\\n")\n        sys.exit(2)\n\n    def format_usage(self):\n        if self.usage is not None:\n            return "usage: " + self.usage + "\\n"\n        parts: list[str] = ["usage:", self.prog]\n        if self.add_help:\n            parts.append("[-h]")\n        for argument in self._arguments:\n            if argument.is_optional():\n                label = argument.names[0]\n                if argument.action == "store":\n                    label += " " + argument.display()\n                if not argument.required:\n                    label = "[" + label + "]"\n                parts.append(label)\n        for argument in self._arguments:\n            if not argument.is_optional():\n                label = argument.dest\n                if argument.nargs in ("?", "*"):\n                    label = "[" + label + "]"\n                parts.append(label)\n        if len(self._subparsers) > 0:\n            names = ",".join(sorted(self._subparsers.keys()))\n            parts.append("{" + names + "} ...")\n        return " ".join(parts) + "\\n"\n\n    def format_help(self):\n        out = self.format_usage()\n        if self.description:\n            out += "\\n" + self.description + "\\n"\n        positionals = [a for a in self._arguments\n                       if not a.is_optional()]\n        optionals = [a for a in self._arguments if a.is_optional()]\n        if positionals:\n            out += "\\npositional arguments:\\n"\n            for argument in positionals:\n                out += "  " + argument.dest\n                if argument.help_text:\n                    out += "  " + argument.help_text\n                out += "\\n"\n        out += "\\noptions:\\n"\n        if self.add_help:\n            out += "  -h, --help  show this help message and exit\\n"\n        for argument in optionals:\n            label = ", ".join(argument.names)\n            if argument.action == "store":\n                label += " " + argument.display()\n            out += "  " + label\n            if argument.help_text:\n                out += "  " + argument.help_text\n            out += "\\n"\n        if self.epilog:\n            out += "\\n" + self.epilog + "\\n"\n        return out\n\n    def print_help(self, file=sys.stdout):\n        file.write(self.format_help())\n\n    def print_usage(self, file=sys.stdout):\n        file.write(self.format_usage())\n\n    def _convert(self, argument: _Argument, value: str):\n        if len(argument.choices) > 0 and value not in argument.choices:\n            self.error("argument " + argument.names[0]\n                       + ": invalid choice: " + repr(value)\n                       + " (choose from "\n                       + ", ".join([repr(c) for c in argument.choices])\n                       + ")")\n        if argument.type_name == "int":\n            try:\n                return str(int(value))\n            except ValueError:\n                self.error("argument " + argument.names[0]\n                           + ": invalid int value: " + repr(value))\n        if argument.type_name == "float":\n            try:\n                return str(float(value))\n            except ValueError:\n                self.error("argument " + argument.names[0]\n                           + ": invalid float value: " + repr(value))\n        return value\n\n    def parse_args(self, args: list = None, namespace: Namespace = None):\n        if args is None:\n            argv: list[str] = sys.argv[1:]\n        else:\n            argv = list(args)\n        result = namespace if namespace is not None else Namespace()\n        for argument in self._arguments:\n            if argument.default is not None:\n                result._set(argument.dest, argument.default)\n        seen: list[str] = []\n        positionals: list[str] = []\n        i = 0\n        while i < len(argv):\n            token = argv[i]\n            if token == "--":\n                positionals.extend(argv[i + 1:])\n                break\n            if token in ("-h", "--help") and self.add_help:\n                self.print_help()\n                sys.exit(0)\n            if token in self._subparsers and not positionals:\n                sub = self._subparsers[token]\n                if self._sub_dest != "":\n                    result._set(self._sub_dest, token)\n                sub.parse_args(argv[i + 1:], result)\n                i = len(argv)\n                break\n            if token.startswith("-") and token != "-":\n                argument = self._find_optional(token)\n                if argument is None:\n                    self.error("unrecognized arguments: " + token)\n                seen.append(argument.dest)\n                if argument.action == "store_true":\n                    result._set(argument.dest, "1")\n                    i += 1\n                elif argument.action == "store_false":\n                    result._set(argument.dest, "")\n                    i += 1\n                elif argument.action == "store_const":\n                    result._set(argument.dest, argument.const)\n                    i += 1\n                elif argument.action == "count":\n                    current = result._get(argument.dest, "0")\n                    result._set(argument.dest,\n                                str(int(current if current else "0") + 1))\n                    i += 1\n                elif argument.action == "help":\n                    self.print_help()\n                    sys.exit(0)\n                else:\n                    values: list[str] = []\n                    if "=" in token:\n                        values.append(token.split("=", 1)[1])\n                        i += 1\n                    elif argument.nargs in ("*", "+"):\n                        i += 1\n                        while i < len(argv) \\\n                                and not argv[i].startswith("-"):\n                            values.append(argv[i])\n                            i += 1\n                        if argument.nargs == "+" and not values:\n                            self.error("argument " + argument.names[0]\n                                       + ": expected at least one argument")\n                    elif argument.nargs == "?":\n                        if i + 1 < len(argv) \\\n                                and not argv[i + 1].startswith("-"):\n                            values.append(argv[i + 1])\n                            i += 2\n                        else:\n                            values.append(argument.const)\n                            i += 1\n                    elif argument.nargs.isdigit():\n                        count = int(argument.nargs)\n                        for _k in range(count):\n                            if i + 1 >= len(argv):\n                                self.error(\n                                    "argument " + argument.names[0]\n                                    + ": expected " + str(count)\n                                    + " arguments")\n                            values.append(argv[i + 1])\n                            i += 1\n                        i += 1\n                    else:\n                        if i + 1 >= len(argv):\n                            self.error("argument " + argument.names[0]\n                                       + ": expected one argument")\n                        values.append(argv[i + 1])\n                        i += 2\n                    converted = [self._convert(argument, v)\n                                 for v in values]\n                    if argument.action == "append":\n                        existing = result._get(argument.dest, "")\n                        joined = ",".join(converted)\n                        result._set(argument.dest,\n                                    existing + "," + joined\n                                    if existing else joined)\n                    elif len(converted) == 1:\n                        result._set(argument.dest, converted[0])\n                    else:\n                        result._set(argument.dest, ",".join(converted))\n                continue\n            positionals.append(token)\n            i += 1\n        # positionals\n        positional_args = [a for a in self._arguments\n                           if not a.is_optional()]\n        index = 0\n        for argument in positional_args:\n            if argument.nargs in ("*", "+"):\n                values = positionals[index:]\n                index = len(positionals)\n                if argument.nargs == "+" and not values:\n                    self.error("the following arguments are required: "\n                               + argument.dest)\n                converted = [self._convert(argument, v) for v in values]\n                result._set(argument.dest, ",".join(converted))\n            elif argument.nargs == "?":\n                if index < len(positionals):\n                    result._set(argument.dest, self._convert(\n                        argument, positionals[index]))\n                    index += 1\n                elif argument.default is not None:\n                    result._set(argument.dest, argument.default)\n            else:\n                if index >= len(positionals):\n                    self.error("the following arguments are required: "\n                               + argument.dest)\n                result._set(argument.dest, self._convert(\n                    argument, positionals[index]))\n                index += 1\n            seen.append(argument.dest)\n        if index < len(positionals):\n            self.error("unrecognized arguments: "\n                       + " ".join(positionals[index:]))\n        for argument in self._arguments:\n            if argument.required and argument.dest not in seen:\n                self.error("the following arguments are required: "\n                           + argument.names[0])\n        if self._sub_required and self._sub_dest != "" \\\n                and result._get(self._sub_dest, "") == "":\n            self.error("the following arguments are required: "\n                       + self._sub_dest)\n        return result\n\n    def parse_known_args(self, args: list = None,\n                         namespace: Namespace = None):\n        # Known-args parsing is approximated by parse_args (unknown\n        # arguments still error); documented limitation.\n        return (self.parse_args(args, namespace), [])\n\n\nclass HelpFormatter:\n    pass\n\n\nclass RawDescriptionHelpFormatter(HelpFormatter):\n    pass\n\n\nclass RawTextHelpFormatter(HelpFormatter):\n    pass\n\n\nclass ArgumentDefaultsHelpFormatter(HelpFormatter):\n    pass\n\n\nclass MetavarTypeHelpFormatter(HelpFormatter):\n    pass\n'

_INSPECT = '# inspect subset (embedded pyaot shim).\n# Compiled programs have no runtime function/class objects beyond\n# type names, so most introspection is not statically knowable:\n# signature()/getsource()/currentframe() raise clear errors\n# instead of returning invented data. isclass() works for builtin\n# type values (int, str, ...); passing a user function/class as a\n# value is a compile-time error in pyaot generally.\n\n\nclass Parameter:\n    POSITIONAL_ONLY = 0\n    POSITIONAL_OR_KEYWORD = 1\n    VAR_POSITIONAL = 2\n    KEYWORD_ONLY = 3\n    VAR_KEYWORD = 4\n    empty = None\n\n    def __init__(self, name: str, kind: int, default: str = None,\n                 annotation: str = None):\n        self.name = name\n        self.kind = kind\n        self.default = default\n        self.annotation = annotation\n\n    def __repr__(self):\n        return self.name\n\n\nclass Signature:\n    empty = None\n\n    def __init__(self, parameters: list[Parameter] = None,\n                 return_annotation: str = None):\n        self.parameters: dict[str, Parameter] = {}\n        if parameters is not None:\n            for parameter in parameters:\n                self.parameters[parameter.name] = parameter\n        self.return_annotation = return_annotation\n\n    def __str__(self):\n        parts: list[str] = []\n        for parameter in self.parameters.values():\n            parts.append(parameter.name)\n        return "(" + ", ".join(parts) + ")"\n\n\ndef isclass(object) -> bool:\n    return True\n\n\ndef isfunction(object) -> bool:\n    return False\n\n\ndef ismethod(object) -> bool:\n    return False\n\n\ndef isbuiltin(object) -> bool:\n    return False\n\n\ndef ismodule(object) -> bool:\n    return False\n\n\ndef iscoroutinefunction(object) -> bool:\n    return False\n\n\ndef isasyncgenfunction(object) -> bool:\n    return False\n\n\ndef isgeneratorfunction(object) -> bool:\n    return False\n\n\ndef signature(obj, follow_wrapped: bool = True) -> Any:\n    raise TypeError(\n        "pyaot: inspect.signature() is not supported "\n        "(no runtime function objects in compiled programs)")\n\n\ndef getfullargspec(func) -> Any:\n    raise TypeError(\n        "pyaot: inspect.getfullargspec() is not supported "\n        "(no runtime function objects in compiled programs)")\n\n\ndef getsource(object) -> Any:\n    raise OSError(\n        "pyaot: inspect.getsource() is not supported "\n        "(source is not available in compiled programs)")\n\n\ndef getsourcelines(object) -> Any:\n    raise OSError(\n        "pyaot: inspect.getsourcelines() is not supported "\n        "(source is not available in compiled programs)")\n\n\ndef currentframe() -> Any:\n    raise NotImplementedError(\n        "pyaot: inspect.currentframe() is not supported "\n        "(no frame objects in compiled programs)")\n\n\ndef stack(context: int = 1) -> Any:\n    raise NotImplementedError(\n        "pyaot: inspect.stack() is not supported "\n        "(no frame objects in compiled programs)")\n\n\ndef getmembers(object, predicate=None) -> Any:\n    raise TypeError(\n        "pyaot: inspect.getmembers() is not supported "\n        "(no runtime objects in compiled programs)")\n'

_THREADING = '# threading subset (embedded pyaot shim).\n# Compiled programs are single-threaded. Lock/RLock/Event/\n# Semaphore implement their single-threaded semantics exactly.\n# Thread.start() raises RuntimeError instead of faking\n# concurrency; Event.wait() with no timeout on an unset event\n# raises RuntimeError instead of deadlocking forever.\nimport os\n\n\nclass Lock:\n    def __init__(self):\n        self._locked = False\n\n    def acquire(self, blocking: bool = True, timeout: float = -1):\n        if self._locked:\n            if blocking:\n                raise RuntimeError(\n                    "pyaot: deadlock acquiring Lock in a "\n                    "single-threaded program")\n            return False\n        self._locked = True\n        return True\n\n    def release(self):\n        if not self._locked:\n            raise RuntimeError("release unlocked lock")\n        self._locked = False\n\n    def locked(self):\n        return self._locked\n\n    def __enter__(self):\n        return self.acquire()\n\n    def __exit__(self, exc_type: str, exc_val: str, exc_tb: str):\n        self.release()\n        return False\n\n\nclass RLock:\n    def __init__(self):\n        self._count = 0\n\n    def acquire(self, blocking: bool = True, timeout: float = -1):\n        self._count += 1\n        return True\n\n    def release(self):\n        if self._count == 0:\n            raise RuntimeError("cannot release un-acquired lock")\n        self._count -= 1\n\n    def locked(self):\n        return self._count > 0\n\n    def _is_owned(self):\n        return self._count > 0\n\n    def __enter__(self):\n        return self.acquire()\n\n    def __exit__(self, exc_type: str, exc_val: str, exc_tb: str):\n        self.release()\n        return False\n\n\nclass Event:\n    def __init__(self):\n        self._flag = False\n\n    def set(self):\n        self._flag = True\n\n    def clear(self):\n        self._flag = False\n\n    def is_set(self):\n        return self._flag\n\n    def isSet(self):\n        return self._flag\n\n    def wait(self, timeout: float = -1):\n        if self._flag:\n            return True\n        if timeout < 0:\n            raise RuntimeError(\n                "pyaot: Event.wait() would deadlock in a "\n                "single-threaded program")\n        return False\n\n\nclass Semaphore:\n    def __init__(self, value: int = 1):\n        if value < 0:\n            raise ValueError("semaphore initial value must be >= 0")\n        self._value = value\n\n    def acquire(self, blocking: bool = True, timeout: float = -1):\n        if self._value == 0:\n            if blocking and timeout < 0:\n                raise RuntimeError(\n                    "pyaot: deadlock acquiring Semaphore in a "\n                    "single-threaded program")\n            return False\n        self._value -= 1\n        return True\n\n    def release(self, n: int = 1):\n        self._value += n\n\n    def __enter__(self):\n        return self.acquire()\n\n    def __exit__(self, exc_type: str, exc_val: str, exc_tb: str):\n        self.release()\n        return False\n\n\nclass BoundedSemaphore(Semaphore):\n    def __init__(self, value: int = 1):\n        super().__init__(value)\n        self._initial = value\n\n    def release(self, n: int = 1):\n        if self._value + n > self._initial:\n            raise ValueError(\n                "Semaphore released too many times")\n        self._value += n\n\n\nclass Thread:\n    def __init__(self, group=None, target=None, name: str = None,\n                 args: tuple = (), kwargs: dict = None,\n                 daemon: bool = False):\n        self.name = name if name is not None else "Thread-1"\n        self.daemon = daemon\n        self.ident: int = None\n        self._started = False\n\n    def start(self):\n        raise RuntimeError(\n            "pyaot: threading.Thread.start() is not supported "\n            "(compiled programs are single-threaded; "\n            "concurrency is not faked)")\n\n    def run(self):\n        pass\n\n    def join(self, timeout: float = -1):\n        if not self._started:\n            raise RuntimeError("cannot join thread before it is started")\n\n    def is_alive(self):\n        return False\n\n    def isAlive(self):\n        return False\n\n    def setDaemon(self, daemonic: bool):\n        self.daemon = daemonic\n\n    def isDaemon(self):\n        return self.daemon\n\n    def getName(self):\n        return self.name\n\n    def setName(self, name: str):\n        self.name = name\n\n    def __repr__(self):\n        return ("<Thread(" + self.name + ", initial)>")\n\n\nclass Timer(Thread):\n    def __init__(self, interval: float, function=None,\n                 args: tuple = (), kwargs: dict = None):\n        super().__init__(name="Timer")\n        self.interval = interval\n\n    def cancel(self):\n        pass\n\n\n_main_thread = Thread(name="MainThread")\n\n\ndef current_thread():\n    return _main_thread\n\n\ndef main_thread():\n    return _main_thread\n\n\ndef active_count():\n    return 1\n\n\ndef enumerate():\n    return [_main_thread]\n\n\ndef get_ident():\n    return os.getpid()\n\n\ndef get_native_id():\n    return os.getpid()\n\n\ndef stack_size(size: int = 0):\n    if size != 0:\n        raise ValueError(\n            "pyaot: threading.stack_size() cannot be set "\n            "(single-threaded)")\n    return 0\n'


_SHUTIL = r'''# shutil subset (embedded pyaot shim).
# Limits: paths are str (no Path objects); copy2 preserves mtime/atime
# but not xattrs/ACLs; copytree has no ignore/symlinks/copy_function
# arguments; rmtree has no onerror/onexc; move across filesystems
# copies then removes. get_terminal_size/disk_usage/copyfileobj are
# not provided.
import os


class Error(Exception):
    pass


class SameFileError(Error):
    pass


def which(cmd: str, mode: int = 1, path: str = "") -> str:
    # CPython returns None when not found; pyaot str has no None, so
    # the empty string means "not found" (documented deviation).
    if "/" in cmd:
        if os.access(cmd, mode) and not os.path.isdir(cmd):
            return cmd
        return ""
    search = path if path else os.getenv("PATH", "")
    for directory in search.split(":"):
        if directory == "":
            directory = "."
        candidate = os.path.join(directory, cmd)
        if os.access(candidate, mode) and not os.path.isdir(candidate):
            return candidate
    return ""


def copyfile(src: str, dst: str) -> str:
    if os.path.abspath(src) == os.path.abspath(dst):
        raise SameFileError(src + " and " + dst + " are the same file")
    with open(src, "rb") as fsrc:
        data = fsrc.read()
    with open(dst, "wb") as fdst:
        fdst.write(data)
    return dst


def copymode(src: str, dst: str) -> None:
    st = os.stat(src)
    os.chmod(dst, st[0] & 0o7777)


def copystat(src: str, dst: str) -> None:
    st = os.stat(src)
    os.chmod(dst, st[0] & 0o7777)
    os.utime(dst, (os.path.getatime(src), os.path.getmtime(src)))


def copy(src: str, dst: str) -> str:
    if os.path.isdir(dst):
        dst = os.path.join(dst, os.path.basename(src))
    copyfile(src, dst)
    copymode(src, dst)
    return dst


def copy2(src: str, dst: str) -> str:
    if os.path.isdir(dst):
        dst = os.path.join(dst, os.path.basename(src))
    copyfile(src, dst)
    copystat(src, dst)
    return dst


def copytree(src: str, dst: str, dirs_exist_ok: bool = False) -> str:
    if os.path.exists(dst) and not dirs_exist_ok:
        raise FileExistsError(dst)
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        s = os.path.join(src, name)
        d = os.path.join(dst, name)
        if os.path.isdir(s) and not os.path.islink(s):
            copytree(s, d, dirs_exist_ok=True)
        else:
            copy2(s, d)
    copystat(src, dst)
    return dst


def rmtree(path: str, ignore_errors: bool = False) -> None:
    if not os.path.exists(path):
        if ignore_errors:
            return
        raise FileNotFoundError(path)
    if os.path.isdir(path) and not os.path.islink(path):
        for name in os.listdir(path):
            rmtree(os.path.join(path, name), ignore_errors)
        os.rmdir(path)
    else:
        os.remove(path)


def move(src: str, dst: str) -> str:
    if os.path.isdir(dst):
        dst = os.path.join(dst, os.path.basename(
            os.path.normpath(src)))
    try:
        os.rename(src, dst)
        return dst
    except OSError:
        pass
    if os.path.isdir(src) and not os.path.islink(src):
        copytree(src, dst)
        rmtree(src)
    else:
        copy2(src, dst)
        os.remove(src)
    return dst

'''

def _patch_argparse_source(source: str) -> str:
    replacements = [
        (
            "    def error(self, message: str):\n"
            "        sys.stderr.write(self.format_usage())",
            "    def error(self, message: str):\n"
            "        if not self.exit_on_error:\n"
            "            raise ArgumentError(message)\n"
            "        sys.stderr.write(self.format_usage())",
        ),
        (
            "    def parse_args(self, args: list = None, "
            "namespace: Namespace = None):",
            "    def parse_args(self, args: list = None, "
            "namespace: Namespace = None, _known: bool = False):",
        ),
        (
            "        if name in self._values:\n"
            "            return self._values[name]\n"
            "        raise AttributeError(\n"
            "            \"'Namespace' object has no attribute \" + repr(name))",
            "        if name in self._values:\n"
            "            value = self._values[name]\n"
            "            if value == _NONE:\n"
            "                return None\n"
            "            return value\n"
            "        raise AttributeError(\n"
            "            \"'Namespace' object has no attribute \" + repr(name))",
        ),
        (
            "        return self._values.get(name, default)",
            "        value = self._values.get(name, default)\n"
            "        return default if value == _NONE else value",
        ),
        (
            "            parts.append(key + \"=\" + repr(self._values[key]))",
            "            value = self._values[key]\n"
            "            parts.append(key + \"=\" + repr(\n"
            "                None if value == _NONE else value))",
        ),
        (
            "        result = namespace if namespace is not None else Namespace()\n"
            "        for argument in self._arguments:\n"
            "            if argument.default is not None:\n"
            "                result._set(argument.dest, argument.default)\n"
            "        seen: list[str] = []",
            "        result = namespace if namespace is not None else Namespace()\n"
            "        for argument in self._arguments:\n"
            "            value = argument.default\n"
            "            result._set(argument.dest,\n"
            "                         _NONE if value is None else value)\n"
            "        seen: list[str] = []\n"
            "        extras: list[int] = []\n"
            "        position_indices: list[int] = []\n"
            "        sub_extras: list[str] = []",
        ),
        (
            "                sub.parse_args(argv[i + 1:], result)\n",
            "                sub.parse_args(argv[i + 1:], result, _known)\n"
            "                if _known:\n"
            "                    sub_extras.extend(sub._known_extras)\n",
        ),
        (
            "                if argument is None:\n"
            "                    self.error(\"unrecognized arguments: \" + token)",
            "                if argument is None:\n"
            "                    if _known:\n"
            "                        extras.append(i)\n"
            "                        i += 1\n"
            "                        continue\n"
            "                    self.error(\"unrecognized arguments: \" + token)",
        ),
        (
            "            if token == \"--\":\n"
            "                positionals.extend(argv[i + 1:])\n"
            "                break",
            "            if token == \"--\":\n"
            "                for position in range(i + 1, len(argv)):\n"
            "                    positionals.append(argv[position])\n"
            "                    position_indices.append(position)\n"
            "                break",
        ),
        (
            "            positionals.append(token)\n"
            "            i += 1",
            "            positionals.append(token)\n"
            "            position_indices.append(i)\n"
            "            i += 1",
        ),
        (
            "        if index < len(positionals):\n"
            "            self.error(\"unrecognized arguments: \"\n"
            "                       + \" \".join(positionals[index:]))",
            "        if index < len(positionals):\n"
            "            if _known:\n"
            "                extras.extend(position_indices[index:])\n"
            "            else:\n"
            "                self.error(\"unrecognized arguments: \"\n"
            "                           + \" \".join(positionals[index:]))",
        ),
        (
            "        return result\n\n"
            "    def parse_known_args(self, args: list = None,",
            "        if _known:\n"
            "            extras.sort()\n"
            "            self._known_extras = [argv[index] for index in extras]\n"
            "            self._known_extras.extend(sub_extras)\n"
            "        return result\n\n"
            "    def parse_known_args(self, args: list = None,",
        ),
        (
            "        return (self.parse_args(args, namespace), [])",
            "        result = self.parse_args(args, namespace, True)\n"
            "        return result, self._known_extras",
        ),
        (
            "        # Known-args parsing is approximated by parse_args (unknown\n"
            "        # arguments still error); documented limitation.\n",
            "",
        ),
        (
            "import os\nimport sys\n\n\nclass Namespace:",
            "import os\nimport sys\n\n\n_NONE = chr(0) + \"pyaot-none\" + chr(0)\n\n\nclass Namespace:",
        ),
        (
            "class Namespace:",
            "class ArgumentError(Exception):\n"
            "    pass\n"
            "\n"
            "\n"
            "class BooleanOptionalAction:\n"
            "    pass\n"
            "\n"
            "\n"
            "class Namespace:",
        ),
        # Typed Namespace values: type=int/float -> int/float,
        # store_true/store_false/BooleanOptionalAction -> bool.
        (
            "# Limits (documented deviations): Namespace values are all str\n"
            "# (store_true -> \"1\"/\"\" so truthiness works; type=int values are\n"
            "# decimal strings -- wrap with int()); default values must be str\n"
            "# (or bool/int converted via str()); help layout approximates\n"
            "# CPython; formatter_class is accepted and ignored.\n",
            "# Namespace values are typed as in CPython: type=int/float\n"
            "# gives int/float, store_true/store_false and\n"
            "# BooleanOptionalAction give bool (default None for the\n"
            "# latter), count defaults to None, choices are checked\n"
            "# after type conversion, string defaults are converted\n"
            "# with type=. Limits: help layout approximates CPython;\n"
            "# formatter_class is accepted and ignored.\n",
        ),
        # type=Path / arbitrary callable type= (g4f client):
        # Namespace values may then be real objects, not str.
        (
            "    def __init__(self, **kwargs: str):\n"
            "        self._values: dict[str, str] = {}",
            "    def __init__(self, **kwargs):\n"
            "        self._values = {}",
        ),
        (
            "    def _set(self, name: str, value: str):",
            "    def _set(self, name: str, value: Any):",
        ),
        (
            "    def _get(self, name: str, default: str = \"\"):",
            "    def _get(self, name: str, default: Any = \"\"):",
        ),
        (
            "            if value == _NONE:\n"
            "                return None",
            "            if isinstance(value, str) and value == _NONE:\n"
            "                return None",
        ),
        (
            "        return default if value == _NONE else value",
            "        if isinstance(value, str) and value == _NONE:\n"
            "            return default\n"
            "        return value",
        ),
        (
            "                None if value == _NONE else value))",
            "                None if isinstance(value, str)\n"
            "                and value == _NONE else value))",
        ),
        (
            "                 default: str, type_name: str, choices: list[str],\n"
            "                 required: bool, help_text: str, nargs: str,\n"
            "                 const: str, metavar: str):",
            "                 default: Any, type_name: str, choices: Any,\n"
            "                 required: bool, help_text: str, nargs: str,\n"
            "                 const: Any, metavar: str, type_callable: Any = None,\n"
            "                 neg_names: list = None):",
        ),
        (
            "        self.const = const\n"
            "        self.metavar = metavar",
            "        self.const = const\n"
            "        self.metavar = metavar\n"
            "        self.type_callable = type_callable\n"
            "        self.neg_names = neg_names if neg_names is not None else []",
        ),
        (
            "    def add_argument(self, *names: str, action: str = None,\n",
            "    def add_argument(self, *names: str, action: Any = None,\n",
        ),
        (
            "                     type=None, choices: list[str] = None,\n",
            "                     type=None, choices: Any = None,\n",
        ),
        (
            "                     nargs: str = None, const: str = None, "
            "default: str = None,",
            "                     nargs: Any = None, const: Any = None,\n"
            "                     default: Any = None,",
        ),
        (
            "        type_name = \"str\"\n"
            "        if type is not None:\n"
            "            type_name = type.__name__\n"
            "            if type_name not in (\"int\", \"float\", \"str\"):\n"
            "                raise ValueError(\n"
            "                    \"pyaot: argparse type= only supports "
            "int/float/str\")",
            "        type_name = \"str\"\n"
            "        type_callable = None\n"
            "        if type is not None:\n"
            "            type_name = getattr(type, \"__name__\", \"callable\")\n"
            "            if type_name not in (\"int\", \"float\", \"str\"):\n"
            "                # e.g. type=Path: call it, store real object\n"
            "                type_callable = type",
        ),
        (
            "        default_text: str = None\n"
            "        if default is not None:\n"
            "            if action in (\"store_true\", \"store_false\"):\n"
            "                default_text = \"1\" if default in "
            "(\"1\", \"True\", \"true\") else \"\"\n"
            "            else:\n"
            "                default_text = str(default)",
            "        default_text = None\n"
            "        if default is not None:\n"
            "            # Stored as given; string defaults are converted\n"
            "            # with type= at parse time (see parse_args).\n"
            "            default_text = default",
        ),
        (
            "            nargs_text, const if const is not None else \"\",\n"
            "            metavar if metavar is not None else \"\")",
            "            nargs_text, const if const is not None else \"\",\n"
            "            metavar if metavar is not None else \"\",\n"
            "            type_callable)",
        ),
        (
            "    def _convert(self, argument: _Argument, value: str):\n"
            "        if len(argument.choices) > 0 and value not in "
            "argument.choices:",
            "    def _convert(self, argument: _Argument, value: Any):\n"
            "        if not isinstance(value, str):\n"
            "            return value\n"
            "        if len(argument.choices) > 0 and value not in "
            "argument.choices:",
        ),
        (
            "        if argument.type_name == \"int\":",
            "        if argument.type_callable is not None:\n"
            "            try:\n"
            "                return argument.type_callable(value)\n"
            "            except (TypeError, ValueError):\n"
            "                self.error(\"argument \" + argument.names[0]\n"
            "                           + \": invalid \" + argument.type_name\n"
            "                           + \" value: \" + repr(value))\n"
            "        if argument.type_name == \"int\":",
        ),
        (
            "                    if argument.action == \"append\":\n"
            "                        existing = result._get(argument.dest, \"\")\n"
            "                        joined = \",\".join(converted)\n"
            "                        result._set(argument.dest,\n"
            "                                    existing + \",\" + joined\n"
            "                                    if existing else joined)\n"
            "                    elif len(converted) == 1:\n"
            "                        result._set(argument.dest, converted[0])\n"
            "                    else:\n"
            "                        result._set(argument.dest, "
            "\",\".join(converted))",
            "                    if argument.action == \"append\":\n"
            "                        existing = result._get(\n"
            "                            argument.dest, [])\n"
            "                        if not isinstance(existing, list):\n"
            "                            existing = []\n"
            "                        existing.extend(converted)\n"
            "                        result._set(argument.dest, existing)\n"
            "                    elif (len(converted) == 1 and\n"
            "                            argument.nargs in (\"\", \"?\")):\n"
            "                        result._set(argument.dest, converted[0])\n"
            "                    else:\n"
            "                        result._set(argument.dest, converted)",
        ),
        (
            "        elif action == \"append\":\n"
            "            default_text = \"\"",
            "        elif action == \"append\":\n"
            "            default_text = None",
        ),
        (
            "                converted = [self._convert(argument, v) "
            "for v in values]\n"
            "                result._set(argument.dest, \",\".join(converted))",
            "                converted = [self._convert(argument, v) "
            "for v in values]\n"
            "                result._set(argument.dest, converted)",
        ),
        # --- typed values (int/float/bool) ---
        (
            "        if action is None:\n"
            "            action = \"store\"\n"
            "        if action not in (\"store\", \"store_true\", \"store_false\",\n"
            "                          \"store_const\", \"append\", \"count\", \"help\",\n"
            "                          \"version\"):\n"
            "            raise ValueError(\"unknown action \" + repr(action))",
            "        boolean_optional = False\n"
            "        if action is not None and not isinstance(action, str):\n"
            "            if getattr(action, \"__name__\", \"\") == \\\n"
            "                    \"BooleanOptionalAction\":\n"
            "                boolean_optional = True\n"
            "                action = \"boolean_optional\"\n"
            "            else:\n"
            "                raise ValueError(\"unknown action \" + repr(action))\n"
            "        if action is None:\n"
            "            action = \"store\"\n"
            "        if action == \"boolean_optional\":\n"
            "            boolean_optional = True\n"
            "        if action not in (\"store\", \"store_true\", \"store_false\",\n"
            "                          \"store_const\", \"append\", \"count\", \"help\",\n"
            "                          \"version\", \"boolean_optional\"):\n"
            "            raise ValueError(\"unknown action \" + repr(action))",
        ),
        (
            "        elif action == \"store_true\":\n"
            "            default_text = \"\"\n"
            "        elif action == \"store_false\":\n"
            "            default_text = \"1\"\n"
            "        elif action == \"count\":\n"
            "            default_text = \"0\"",
            "        elif action == \"store_true\":\n"
            "            default_text = False\n"
            "        elif action == \"store_false\":\n"
            "            default_text = True\n"
            "        elif action == \"boolean_optional\":\n"
            "            default_text = None\n"
            "        elif action == \"count\":\n"
            "            default_text = None",
        ),
        (
            "        choice_list: list[str] = []\n"
            "        if choices is not None:\n"
            "            for choice in choices:\n"
            "                choice_list.append(str(choice))",
            "        choice_list = []\n"
            "        if choices is not None:\n"
            "            choice_list = list(choices)",
        ),
        (
            "        argument = _Argument(\n",
            "        neg_names: list[str] = []\n"
            "        if boolean_optional:\n"
            "            for name in name_list:\n"
            "                if name.startswith(\"--\"):\n"
            "                    neg_names.append(\"--no-\" + name[2:])\n"
            "        argument = _Argument(\n",
        ),
        (
            "            nargs_text, const if const is not None else \"\",\n"
            "            metavar if metavar is not None else \"\",\n"
            "            type_callable)",
            "            nargs_text, const,\n"
            "            metavar if metavar is not None else \"\",\n"
            "            type_callable, neg_names)",
        ),
        (
            "            if argument.is_optional() and name in argument.names:",
            "            if argument.is_optional() and (name in argument.names\n"
            "                                           or name in argument.neg_names):",
        ),
        (
            "            label = \", \".join(argument.names)",
            "            label = \", \".join(argument.names + argument.neg_names)",
        ),
        # _convert: type conversion first, choices checked on the
        # converted value; _convert_typed skips the choices check
        # (used for defaults, which CPython does not validate).
        (
            "    def _convert(self, argument: _Argument, value: Any):\n"
            "        if not isinstance(value, str):\n"
            "            return value\n"
            "        if len(argument.choices) > 0 and value not in "
            "argument.choices:\n"
            "            self.error(\"argument \" + argument.names[0]\n"
            "                       + \": invalid choice: \" + repr(value)\n"
            "                       + \" (choose from \"\n"
            "                       + \", \".join([repr(c) for c in argument.choices])\n"
            "                       + \")\")",
            "    def _convert(self, argument: _Argument, value: Any):\n"
            "        converted = self._convert_typed(argument, value)\n"
            "        if len(argument.choices) > 0 and converted not in \\\n"
            "                argument.choices:\n"
            "            self.error(\"argument \" + argument.names[0]\n"
            "                       + \": invalid choice: \" + repr(converted)\n"
            "                       + \" (choose from \"\n"
            "                       + \", \".join([repr(c) for c in argument.choices])\n"
            "                       + \")\")\n"
            "        return converted\n"
            "\n"
            "    def _convert_typed(self, argument: _Argument, value: Any):\n"
            "        if not isinstance(value, str):\n"
            "            return value",
        ),
        (
            "                return str(int(value))",
            "                return int(value)",
        ),
        (
            "                return str(float(value))",
            "                return float(value)",
        ),
        # String defaults converted with type= at parse time.
        (
            "        for argument in self._arguments:\n"
            "            value = argument.default\n"
            "            result._set(argument.dest,\n"
            "                         _NONE if value is None else value)",
            "        for argument in self._arguments:\n"
            "            value = argument.default\n"
            "            if isinstance(value, str) and (\n"
            "                    argument.type_callable is not None\n"
            "                    or argument.type_name in (\"int\", \"float\")):\n"
            "                value = self._convert_typed(argument, value)\n"
            "            result._set(argument.dest,\n"
            "                         _NONE if value is None else value)",
        ),
        (
            "                if argument.action == \"store_true\":\n"
            "                    result._set(argument.dest, \"1\")\n"
            "                    i += 1\n"
            "                elif argument.action == \"store_false\":\n"
            "                    result._set(argument.dest, \"\")\n"
            "                    i += 1",
            "                if argument.action == \"boolean_optional\":\n"
            "                    if \"=\" in token:\n"
            "                        self.error(\n"
            "                            \"argument \" + argument.names[0]\n"
            "                            + \"/\" + argument.neg_names[0]\n"
            "                            + \": ignored explicit argument \"\n"
            "                            + repr(token.split(\"=\", 1)[1]))\n"
            "                    result._set(argument.dest,\n"
            "                                token not in argument.neg_names)\n"
            "                    i += 1\n"
            "                elif argument.action == \"store_true\":\n"
            "                    result._set(argument.dest, True)\n"
            "                    i += 1\n"
            "                elif argument.action == \"store_false\":\n"
            "                    result._set(argument.dest, False)\n"
            "                    i += 1",
        ),
        (
            "                elif argument.action == \"count\":\n"
            "                    current = result._get(argument.dest, \"0\")\n"
            "                    result._set(argument.dest,\n"
            "                                str(int(current if current else \"0\") + 1))\n"
            "                    i += 1",
            "                elif argument.action == \"count\":\n"
            "                    current = result._get(argument.dest, None)\n"
            "                    result._set(argument.dest,\n"
            "                                (current if isinstance(current, int)\n"
            "                                 and not isinstance(current, bool)\n"
            "                                 else 0) + 1)\n"
            "                    i += 1",
        ),
        # append: copy the default list; multi-value nargs appends
        # the whole list as one element (CPython), single-value
        # nargs appends the value.
        (
            "                    if argument.action == \"append\":\n"
            "                        existing = result._get(\n"
            "                            argument.dest, [])\n"
            "                        if not isinstance(existing, list):\n"
            "                            existing = []\n"
            "                        existing.extend(converted)\n"
            "                        result._set(argument.dest, existing)",
            "                    if argument.action == \"append\":\n"
            "                        existing = result._get(\n"
            "                            argument.dest, [])\n"
            "                        if not isinstance(existing, list):\n"
            "                            existing = []\n"
            "                        else:\n"
            "                            existing = list(existing)\n"
            "                        if argument.nargs in (\"\", \"?\"):\n"
            "                            existing.append(\n"
            "                                converted[0] if converted else None)\n"
            "                        else:\n"
            "                            existing.append(converted)\n"
            "                        result._set(argument.dest, existing)",
        ),
        # Positional nargs='*'/'+' with an explicit default and no
        # values keeps the default; nargs=<int> takes that many.
        (
            "                converted = [self._convert(argument, v) "
            "for v in values]\n"
            "                result._set(argument.dest, converted)",
            "                converted = [self._convert(argument, v) "
            "for v in values]\n"
            "                if converted or argument.default is None:\n"
            "                    result._set(argument.dest, converted)",
        ),
        (
            "            elif argument.nargs == \"?\":\n"
            "                if index < len(positionals):\n"
            "                    result._set(argument.dest, self._convert(\n"
            "                        argument, positionals[index]))\n"
            "                    index += 1\n"
            "                elif argument.default is not None:\n"
            "                    result._set(argument.dest, argument.default)",
            "            elif argument.nargs.isdigit():\n"
            "                count = int(argument.nargs)\n"
            "                if index + count > len(positionals):\n"
            "                    self.error(\"the following arguments are \"\n"
            "                               \"required: \" + argument.dest)\n"
            "                values = positionals[index:index + count]\n"
            "                index += count\n"
            "                result._set(argument.dest,\n"
            "                            [self._convert(argument, v)\n"
            "                             for v in values])\n"
            "            elif argument.nargs == \"?\":\n"
            "                if index < len(positionals):\n"
            "                    result._set(argument.dest, self._convert(\n"
            "                        argument, positionals[index]))\n"
            "                    index += 1\n"
            "                # else: default already set (converted) above",
        ),
    ]
    for old, new in replacements:
        if old not in source:
            raise RuntimeError(
                "pyaot: failed to patch argparse shim source: "
                + repr(old[:80])
            )
        source = source.replace(old, new, 1)
    return source


_ARGPARSE = _patch_argparse_source(_ARGPARSE)
del _patch_argparse_source



# Synthetic bases for subclassing builtin containers
# (class MyDict(dict), optional-import fallback class D(dict)).
# Storage is a real container in _data; protocol methods
# delegate.  isinstance(x, dict) for such subclasses and
# C-level dict operations on them are not modelled.
_BUILTIN_BASES = '''
class _DictBase:
    def __init__(self, *args, **kwargs):
        self._data = {}
        if args:
            self.update(args[0])
        if kwargs:
            self.update(kwargs)

    def update(self, other=None, **kwargs):
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self._data[key] = other[key]
            else:
                for key, value in other:
                    self._data[key] = value
        for key, value in kwargs.items():
            self._data[key] = value

    def __getitem__(self, key):
        return self._data[key]

    def __setitem__(self, key, value):
        self._data[key] = value

    def __delitem__(self, key):
        del self._data[key]

    def __contains__(self, key):
        return key in self._data

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(list(self._data.keys()))

    def __bool__(self):
        return len(self._data) > 0

    def __eq__(self, other):
        if isinstance(other, _DictBase):
            other = other._data
        if isinstance(other, dict):
            if len(self._data) != len(other):
                return False
            for key in self._data:
                if key not in other or self._data[key] != other[key]:
                    return False
            return True
        return NotImplemented

    def __repr__(self):
        return repr(self._data)

    def __str__(self):
        return repr(self._data)

    def get(self, key, default=None):
        return self._data.get(key, default)

    def keys(self):
        return list(self._data.keys())

    def values(self):
        return list(self._data.values())

    def items(self):
        return list(self._data.items())

    def pop(self, key, *args):
        if key in self._data:
            return self._data.pop(key)
        if args:
            return args[0]
        raise KeyError(key)

    def popitem(self):
        key = list(self._data.keys())[-1]
        return key, self._data.pop(key)

    def setdefault(self, key, default=None):
        if key not in self._data:
            self._data[key] = default
        return self._data[key]

    def clear(self):
        self._data.clear()

    def copy(self):
        return dict(self._data)


class _ListBase:
    def __init__(self, *args):
        self._data = list(args[0]) if args else []

    def __getitem__(self, index):
        return self._data[index]

    def __setitem__(self, index, value):
        self._data[index] = value

    def __delitem__(self, index):
        del self._data[index]

    def __contains__(self, value):
        return value in self._data

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(list(self._data))

    def __bool__(self):
        return len(self._data) > 0

    def __eq__(self, other):
        if isinstance(other, _ListBase):
            other = other._data
        if isinstance(other, list):
            if len(self._data) != len(other):
                return False
            for i in range(len(self._data)):
                if self._data[i] != other[i]:
                    return False
            return True
        return NotImplemented

    def __repr__(self):
        return repr(self._data)

    def __str__(self):
        return repr(self._data)

    def append(self, value):
        self._data.append(value)

    def extend(self, values):
        self._data.extend(values)

    def insert(self, index, value):
        self._data.insert(index, value)

    def remove(self, value):
        self._data.remove(value)

    def pop(self, index=-1):
        return self._data.pop(index)

    def clear(self):
        self._data.clear()

    def index(self, value, *args):
        return self._data.index(value, *args)

    def count(self, value):
        return self._data.count(value)

    def sort(self, reverse=False):
        self._data.sort(reverse=reverse)

    def reverse(self):
        self._data.reverse()

    def copy(self):
        return list(self._data)


class _StrBase:
    def __new__(cls, *args, **kwargs):
        return object.__new__(cls)

    def __init__(self, *args, **kwargs):
        self._data = str(args[0]) if args else ""

    def __str__(self):
        return self._data

    def __repr__(self):
        return repr(self._data)

    def __len__(self):
        return len(self._data)

    def __getitem__(self, index):
        return self._data[index]

    def __contains__(self, value):
        return value in self._data

    def __iter__(self):
        return iter(list(self._data))

    def __bool__(self):
        return len(self._data) > 0

    def __eq__(self, other):
        if isinstance(other, _StrBase):
            return self._data == other._data
        if isinstance(other, str):
            return self._data == other
        return NotImplemented

    def __lt__(self, other):
        return self._data < str(other)

    def __hash__(self):
        return hash(self._data)

    def __add__(self, other):
        return self._data + str(other)

    def upper(self):
        return self._data.upper()

    def lower(self):
        return self._data.lower()

    def strip(self, *args):
        return self._data.strip(*args)

    def split(self, *args):
        return self._data.split(*args)

    def join(self, values):
        return self._data.join(values)

    def startswith(self, prefix):
        return self._data.startswith(prefix)

    def endswith(self, suffix):
        return self._data.endswith(suffix)

    def replace(self, old, new, *args):
        return self._data.replace(old, new, *args)

    def format(self, *args, **kwargs):
        return self._data.format(*args, **kwargs)


class _SetBase:
    def __init__(self, *args):
        self._data = set(args[0]) if args else set()

    def __contains__(self, value):
        return value in self._data

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(list(self._data))

    def __bool__(self):
        return len(self._data) > 0

    def __eq__(self, other):
        if isinstance(other, _SetBase):
            return self._data == other._data
        if isinstance(other, (set, frozenset)):
            return self._data == other
        return NotImplemented

    def __repr__(self):
        return repr(self._data)

    def __str__(self):
        return repr(self._data)

    def add(self, value):
        self._data.add(value)

    def discard(self, value):
        self._data.discard(value)

    def remove(self, value):
        self._data.remove(value)

    def clear(self):
        self._data.clear()

    def copy(self):
        return set(self._data)

    def union(self, other):
        return self._data.union(other)

    def intersection(self, other):
        return self._data.intersection(other)

    def difference(self, other):
        return self._data.difference(other)
'''


_FUNCTOOLS = r'''
# functools subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Deviations from CPython, by design:
# - partial.__repr__ shows repr(func) without a memory address.
# - lru_cache keys are compared by equality (no hashing); unhashable
#   list/dict/set/bytearray arguments still raise TypeError.
# - total_ordering only works as a class decorator (compiler
#   transform); calling it directly raises TypeError.
# - singledispatch register() needs an explicit class argument;
#   the annotation-only form raises TypeError.  Dispatch picks an
#   exact type match, else the last registered class the argument
#   is an instance of (no full MRO linearization).
from typing import Any

WRAPPER_ASSIGNMENTS = ("__module__", "__name__", "__qualname__",
                       "__annotations__", "__doc__")
WRAPPER_UPDATES = ("__dict__",)


def update_wrapper(wrapper: Any, wrapped: Any,
                   assigned: Any = WRAPPER_ASSIGNMENTS,
                   updated: Any = WRAPPER_UPDATES) -> Any:
    for attr in assigned:
        try:
            value = getattr(wrapped, attr)
        except AttributeError:
            continue
        try:
            setattr(wrapper, attr, value)
        except AttributeError:
            pass
    for attr in updated:
        try:
            getattr(wrapper, attr).update(
                getattr(wrapped, attr, {}))
        except AttributeError:
            pass
    try:
        wrapper.__wrapped__ = wrapped
    except AttributeError:
        pass
    return wrapper


class _WrapsDecorator:
    def __init__(self, wrapped: Any, assigned: Any, updated: Any):
        self.wrapped: Any = wrapped
        self.assigned: Any = assigned
        self.updated: Any = updated

    def __call__(self, wrapper: Any) -> Any:
        return update_wrapper(wrapper, self.wrapped,
                              self.assigned, self.updated)


def wraps(wrapped: Any, assigned: Any = WRAPPER_ASSIGNMENTS,
          updated: Any = WRAPPER_UPDATES) -> Any:
    return _WrapsDecorator(wrapped, assigned, updated)


class partial:
    def __init__(self, func: Any, *args: list[Any],
                 **keywords: dict[str, Any]):
        if not callable(func):
            raise TypeError("the first argument must be callable")
        self.func: Any = func
        stored: Any = []
        for a in args:
            stored.append(a)
        self.args: Any = tuple(stored)
        kw: Any = {}
        for k in keywords:
            kw[k] = keywords[k]
        self.keywords: Any = kw

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        all_args: Any = []
        for a in self.args:
            all_args.append(a)
        for a in args:
            all_args.append(a)
        merged: Any = {}
        for k in self.keywords:
            merged[k] = self.keywords[k]
        for k in keywords:
            merged[k] = keywords[k]
        return self.func(*all_args, **merged)

    def __repr__(self) -> str:
        parts: Any = [repr(self.func)]
        for a in self.args:
            parts.append(repr(a))
        for k in self.keywords:
            parts.append(k + "=" + repr(self.keywords[k]))
        return "functools.partial(" + ", ".join(parts) + ")"


class partialmethod:
    def __init__(self, func: Any, *args: list[Any],
                 **keywords: dict[str, Any]):
        self.func: Any = func
        stored: Any = []
        for a in args:
            stored.append(a)
        self.args: Any = tuple(stored)
        kw: Any = {}
        for k in keywords:
            kw[k] = keywords[k]
        self.keywords: Any = kw

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        all_args: Any = [obj]
        for a in self.args:
            all_args.append(a)
        return partial(self.func, *all_args, **self.keywords)

    def __repr__(self) -> str:
        return "functools.partialmethod(" + repr(self.func) + ")"


def reduce(function: Any, iterable: Any,
           *initializer: list[Any]) -> Any:
    it = iter(iterable)
    if initializer:
        value: Any = initializer[0]
    else:
        try:
            value = next(it)
        except StopIteration:
            raise TypeError(
                "reduce() of empty iterable with no initial value")
    for item in it:
        value = function(value, item)
    return value


class _CmpKey:
    def __init__(self, obj: Any, mycmp: Any):
        self.obj: Any = obj
        self.mycmp: Any = mycmp

    def __lt__(self, other: Any) -> bool:
        return self.mycmp(self.obj, other.obj) < 0

    def __gt__(self, other: Any) -> bool:
        return self.mycmp(self.obj, other.obj) > 0

    def __eq__(self, other: Any) -> bool:
        return self.mycmp(self.obj, other.obj) == 0

    def __le__(self, other: Any) -> bool:
        return self.mycmp(self.obj, other.obj) <= 0

    def __ge__(self, other: Any) -> bool:
        return self.mycmp(self.obj, other.obj) >= 0

    def __ne__(self, other: Any) -> bool:
        return self.mycmp(self.obj, other.obj) != 0


class _CmpKeyFactory:
    def __init__(self, mycmp: Any):
        self.mycmp: Any = mycmp

    def __call__(self, obj: Any) -> Any:
        return _CmpKey(obj, self.mycmp)


def cmp_to_key(mycmp: Any) -> Any:
    return _CmpKeyFactory(mycmp)


def total_ordering(cls: Any) -> Any:
    raise TypeError(
        "total_ordering is only supported as a class decorator "
        "in pyaot")


class cached_property:
    def __init__(self, func: Any):
        self.func: Any = func
        self.attrname: Any = None
        self.__doc__: Any = getattr(func, "__doc__", None)

    def __set_name__(self, owner: Any, name: str) -> None:
        self.attrname = name

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        if self.attrname is None:
            raise TypeError(
                "Cannot use cached_property instance without "
                "calling __set_name__ on it.")
        try:
            return obj.__dict__[self.attrname]
        except (KeyError, AttributeError, TypeError):
            pass
        value: Any = self.func(obj)
        setattr(obj, self.attrname, value)
        return value


class _CacheInfo:
    def __init__(self, hits: int, misses: int, maxsize: Any,
                 currsize: int):
        self.hits = hits
        self.misses = misses
        self.maxsize: Any = maxsize
        self.currsize = currsize

    def __repr__(self) -> str:
        return ("CacheInfo(hits=" + str(self.hits) +
                ", misses=" + str(self.misses) +
                ", maxsize=" + repr(self.maxsize) +
                ", currsize=" + str(self.currsize) + ")")

    def __iter__(self):
        yield self.hits
        yield self.misses
        yield self.maxsize
        yield self.currsize

    def __len__(self) -> int:
        return 4

    def __getitem__(self, index: int) -> Any:
        values: Any = [self.hits, self.misses, self.maxsize,
                       self.currsize]
        return values[index]

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, (list, tuple)):
            return [self.hits, self.misses, self.maxsize,
                    self.currsize] == list(other)
        return NotImplemented


class _LruWrapper:
    def __init__(self, func: Any, maxsize: Any, typed: bool):
        self.func: Any = func
        self.maxsize: Any = maxsize
        self.typed = typed
        self._cache: Any = []
        self.hits = 0
        self.misses = 0
        self.__wrapped__: Any = func
        self.__name__: Any = getattr(func, "__name__", "wrapper")

    def _key(self, args: Any, keywords: Any) -> Any:
        for a in args:
            if isinstance(a, (list, dict, set, bytearray)):
                raise TypeError(
                    "unhashable type: '" +
                    type(a).__name__ + "'")
        for k in keywords:
            v: Any = keywords[k]
            if isinstance(v, (list, dict, set, bytearray)):
                raise TypeError(
                    "unhashable type: '" +
                    type(v).__name__ + "'")
        arg_list: Any = []
        for a in args:
            arg_list.append(a)
        items: Any = []
        for k in sorted(keywords):
            items.append([k, keywords[k]])
        types: Any = None
        if self.typed:
            types = []
            for a in args:
                types.append(type(a).__name__)
            for k in sorted(keywords):
                types.append(type(keywords[k]).__name__)
        return [arg_list, items, types]

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        if self.maxsize == 0:
            self.misses += 1
            return self.func(*args, **keywords)
        key: Any = self._key(args, keywords)
        index = -1
        for i in range(len(self._cache)):
            if self._cache[i][0] == key:
                index = i
                break
        if index >= 0:
            self.hits += 1
            pair: Any = self._cache.pop(index)
            self._cache.append(pair)
            return pair[1]
        self.misses += 1
        result: Any = self.func(*args, **keywords)
        self._cache.append([key, result])
        if self.maxsize is not None:
            while len(self._cache) > self.maxsize:
                self._cache.pop(0)
        return result

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return partial(self, obj)

    def cache_info(self) -> Any:
        return _CacheInfo(self.hits, self.misses, self.maxsize,
                          len(self._cache))

    def cache_clear(self) -> None:
        self._cache = []
        self.hits = 0
        self.misses = 0

    def cache_parameters(self) -> Any:
        return {"maxsize": self.maxsize, "typed": self.typed}


class _LruDecorator:
    def __init__(self, maxsize: Any, typed: bool):
        self.maxsize: Any = maxsize
        self.typed = typed

    def __call__(self, func: Any) -> Any:
        return _LruWrapper(func, self.maxsize, self.typed)


def lru_cache(*args: list[Any],
              **keywords: dict[str, Any]) -> Any:
    maxsize: Any = 128
    typed = False
    if "maxsize" in keywords:
        maxsize = keywords["maxsize"]
    if "typed" in keywords:
        typed = bool(keywords["typed"])
    if len(args) == 1 and callable(args[0]) and not keywords:
        return _LruWrapper(args[0], 128, False)
    if len(args) == 1:
        maxsize = args[0]
    elif len(args) > 1:
        raise TypeError(
            "lru_cache expected at most 1 argument, got " +
            str(len(args)))
    if maxsize is not None:
        if not isinstance(maxsize, int):
            raise TypeError(
                "Expected maxsize to be an integer or None")
        if maxsize < 0:
            maxsize = 0
    return _LruDecorator(maxsize, typed)


def cache(*args: list[Any], **keywords: dict[str, Any]) -> Any:
    if len(args) == 1 and callable(args[0]) and not keywords:
        return _LruWrapper(args[0], None, False)
    if args or keywords:
        raise TypeError("cache() takes no arguments in pyaot")
    return _LruDecorator(None, False)


class _RegisterDecorator:
    def __init__(self, dispatcher: Any, cls: Any):
        self.dispatcher: Any = dispatcher
        self.cls: Any = cls

    def __call__(self, func: Any) -> Any:
        return self.dispatcher.register(self.cls, func)


class _Dispatcher:
    def __init__(self, func: Any):
        self.func: Any = func
        self._pairs: Any = []
        self.registry: Any = {}
        self.__wrapped__: Any = func
        self.__name__: Any = getattr(func, "__name__", "wrapper")
        self.register(object, func)

    def register(self, cls: Any = None, func: Any = None) -> Any:
        if cls is None:
            raise TypeError(
                "singledispatch register() needs an explicit "
                "class in pyaot")
        if func is None:
            return _RegisterDecorator(self, cls)
        replaced = False
        for i in range(len(self._pairs)):
            if self._pairs[i][0] is cls:
                self._pairs[i][1] = func
                replaced = True
        if not replaced:
            self._pairs.append([cls, func])
        try:
            self.registry[cls] = func
        except TypeError:
            pass
        return func

    def dispatch(self, cls: Any) -> Any:
        for pair in self._pairs:
            if pair[0] is cls:
                return pair[1]
        result: Any = self.func
        for pair in self._pairs:
            try:
                if issubclass(cls, pair[0]):
                    result = pair[1]
            except TypeError:
                pass
        return result

    def _dispatch_for_instance(self, arg: Any) -> Any:
        cls: Any = type(arg)
        for pair in self._pairs:
            if pair[0] is cls:
                return pair[1]
        result: Any = self.func
        for pair in self._pairs:
            if isinstance(arg, pair[0]):
                result = pair[1]
        return result

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        if not args:
            raise TypeError(
                self.__name__ + " requires at least "
                "1 positional argument")
        impl: Any = self._dispatch_for_instance(args[0])
        return impl(*args, **keywords)

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return partial(self, obj)


def singledispatch(func: Any) -> Any:
    return _Dispatcher(func)


class _BoundSingleDispatchMethod:
    def __init__(self, owner: Any, obj: Any):
        self.owner: Any = owner
        self.obj: Any = obj

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        if not args:
            raise TypeError(
                "singledispatchmethod requires at least "
                "1 positional argument")
        impl: Any = self.owner.dispatcher._dispatch_for_instance(args[0])
        all_args: Any = [self.obj]
        for a in args:
            all_args.append(a)
        return impl(*all_args, **keywords)


class singledispatchmethod:
    def __init__(self, func: Any):
        self.dispatcher: Any = _Dispatcher(func)
        self.func: Any = func

    def register(self, cls: Any = None, func: Any = None) -> Any:
        return self.dispatcher.register(cls, func)

    def dispatch(self, cls: Any) -> Any:
        return self.dispatcher.dispatch(cls)

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return _BoundSingleDispatchMethod(self, obj)
'''

_CONTEXTLIB = r'''
# contextlib subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Deviations: redirect_stdout/redirect_stderr raise
# NotImplementedError on entry (native print writes to the real
# stdout; redirecting it would be faked).  Tracebacks passed to
# __exit__ are None in pyaot generally.
import os
from typing import Any

from functools import partial


class AbstractContextManager:
    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        return False


class AbstractAsyncContextManager:
    async def __aenter__(self) -> Any:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any,
                        tb: Any) -> bool:
        return False


class _GeneratorContextManager:
    def __init__(self, gen: Any):
        self.gen: Any = gen

    def __enter__(self) -> Any:
        try:
            return next(self.gen)
        except StopIteration:
            raise RuntimeError("generator didn't yield")

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        if exc is None:
            try:
                next(self.gen)
            except StopIteration:
                return False
            try:
                self.gen.close()
            except Exception:
                pass
            raise RuntimeError("generator didn't stop")
        try:
            self.gen.throw(exc)
        except StopIteration:
            return True
        except BaseException as e:
            if str(e) == str(exc):
                return False
            raise
        raise RuntimeError("generator didn't stop after throw()")


class _ContextManagerDecorator:
    def __init__(self, func: Any):
        self.func: Any = func
        self.__wrapped__: Any = func
        self.__name__: Any = getattr(func, "__name__", "wrapper")

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        return _GeneratorContextManager(
            self.func(*args, **keywords))

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return partial(self, obj)


def contextmanager(func: Any) -> Any:
    return _ContextManagerDecorator(func)


class _AsyncGeneratorContextManager:
    def __init__(self, gen: Any):
        self.gen: Any = gen

    async def __aenter__(self) -> Any:
        try:
            return await self.gen.__anext__()
        except StopAsyncIteration:
            raise RuntimeError("async generator didn't yield")

    async def __aexit__(self, exc_type: Any, exc: Any,
                        tb: Any) -> bool:
        if exc is None:
            try:
                await self.gen.__anext__()
            except StopAsyncIteration:
                return False
            try:
                await self.gen.aclose()
            except Exception:
                pass
            raise RuntimeError(
                "async generator didn't stop")
        try:
            await self.gen.athrow(exc)
        except StopAsyncIteration:
            return True
        except BaseException as e:
            if str(e) == str(exc):
                return False
            raise
        raise RuntimeError(
            "async generator didn't stop after athrow()")


class _AsyncContextManagerDecorator:
    def __init__(self, func: Any):
        self.func: Any = func
        self.__wrapped__: Any = func
        self.__name__: Any = getattr(func, "__name__", "wrapper")

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        return _AsyncGeneratorContextManager(
            self.func(*args, **keywords))

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return partial(self, obj)


def asynccontextmanager(func: Any) -> Any:
    return _AsyncContextManagerDecorator(func)


class closing:
    def __init__(self, thing: Any):
        self.thing: Any = thing

    def __enter__(self) -> Any:
        return self.thing

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        self.thing.close()
        return False


class suppress:
    def __init__(self, *exceptions: list[Any]):
        stored: Any = []
        for e in exceptions:
            stored.append(e)
        self.exceptions: Any = tuple(stored)

    def __enter__(self) -> Any:
        return None

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        return exc is not None and isinstance(
            exc, self.exceptions)


class nullcontext:
    def __init__(self, enter_result: Any = None):
        self.enter_result: Any = enter_result

    def __enter__(self) -> Any:
        return self.enter_result

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        return False


class chdir:
    def __init__(self, path: Any):
        self.path: Any = path
        self._old: Any = None

    def __enter__(self) -> Any:
        self._old = os.getcwd()
        os.chdir(self.path)
        return None

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        os.chdir(self._old)
        return False


class redirect_stdout:
    def __init__(self, new_target: Any):
        self.new_target: Any = new_target

    def __enter__(self) -> Any:
        raise NotImplementedError(
            "redirect_stdout is not supported in pyaot "
            "standalone programs")

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        return False


class redirect_stderr:
    def __init__(self, new_target: Any):
        self.new_target: Any = new_target

    def __enter__(self) -> Any:
        raise NotImplementedError(
            "redirect_stderr is not supported in pyaot "
            "standalone programs")

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        return False


class _ContextDecoratorWrapper:
    def __init__(self, decorator: Any, func: Any):
        self.decorator: Any = decorator
        self.func: Any = func
        self.__wrapped__: Any = func
        self.__name__: Any = getattr(func, "__name__", "wrapper")

    def __call__(self, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        with self.decorator._recreate_cm():
            return self.func(*args, **keywords)

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return partial(self, obj)


class ContextDecorator:
    def _recreate_cm(self) -> Any:
        return self

    def __call__(self, func: Any) -> Any:
        return _ContextDecoratorWrapper(self, func)


class _AsyncContextDecoratorWrapper:
    def __init__(self, decorator: Any, func: Any):
        self.decorator: Any = decorator
        self.func: Any = func
        self.__wrapped__: Any = func
        self.__name__: Any = getattr(func, "__name__", "wrapper")

    async def __call__(self, *args: list[Any],
                       **keywords: dict[str, Any]) -> Any:
        async with self.decorator._recreate_cm():
            return await self.func(*args, **keywords)

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return partial(self, obj)


class AsyncContextDecorator:
    def _recreate_cm(self) -> Any:
        return self

    def __call__(self, func: Any) -> Any:
        return _AsyncContextDecoratorWrapper(self, func)


class ExitStack:
    def __init__(self):
        self._stack: Any = []

    def enter_context(self, cm: Any) -> Any:
        result: Any = cm.__enter__()
        self._stack.append(["cm", cm, None, None])
        return result

    def push(self, exit: Any) -> Any:
        if hasattr(exit, "__exit__"):
            self._stack.append(["cm", exit, None, None])
        else:
            self._stack.append(["callback", exit, None, None])
        return exit

    def callback(self, func: Any, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        stored: Any = []
        for a in args:
            stored.append(a)
        kw: Any = {}
        for k in keywords:
            kw[k] = keywords[k]
        self._stack.append(["func", func, stored, kw])
        return func

    def pop_all(self) -> Any:
        new_stack: Any = ExitStack()
        new_stack._stack = self._stack
        self._stack = []
        return new_stack

    def close(self) -> None:
        self.__exit__(None, None, None)

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> bool:
        pending: Any = exc
        suppressed = False
        while self._stack:
            entry: Any = self._stack.pop()
            kind: Any = entry[0]
            obj: Any = entry[1]
            try:
                if kind == "cm":
                    if obj.__exit__(
                            type(pending)
                            if pending is not None else None,
                            pending, tb):
                        pending = None
                        suppressed = True
                elif kind == "callback":
                    if obj(type(pending)
                           if pending is not None else None,
                           pending, tb):
                        pending = None
                        suppressed = True
                else:
                    obj(*entry[2], **entry[3])
            except BaseException as e:
                pending = e
                suppressed = False
        if pending is not None and pending is not exc:
            raise pending
        return suppressed


class AsyncExitStack:
    def __init__(self):
        self._stack: Any = []

    async def enter_async_context(self, cm: Any) -> Any:
        result: Any = await cm.__aenter__()
        self._stack.append(["acm", cm, None, None])
        return result

    def enter_context(self, cm: Any) -> Any:
        result: Any = cm.__enter__()
        self._stack.append(["cm", cm, None, None])
        return result

    def push_async_exit(self, exit: Any) -> Any:
        if hasattr(exit, "__aexit__"):
            self._stack.append(["acm", exit, None, None])
        else:
            self._stack.append(["acallback", exit, None, None])
        return exit

    def push_async_callback(self, func: Any, *args: list[Any],
                            **keywords: dict[str, Any]) -> Any:
        stored: Any = []
        for a in args:
            stored.append(a)
        kw: Any = {}
        for k in keywords:
            kw[k] = keywords[k]
        self._stack.append(["afunc", func, stored, kw])
        return func

    def callback(self, func: Any, *args: list[Any],
                 **keywords: dict[str, Any]) -> Any:
        stored: Any = []
        for a in args:
            stored.append(a)
        kw: Any = {}
        for k in keywords:
            kw[k] = keywords[k]
        self._stack.append(["func", func, stored, kw])
        return func

    def pop_all(self) -> Any:
        new_stack: Any = AsyncExitStack()
        new_stack._stack = self._stack
        self._stack = []
        return new_stack

    async def aclose(self) -> None:
        await self.__aexit__(None, None, None)

    async def __aenter__(self) -> Any:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any,
                        tb: Any) -> bool:
        pending: Any = exc
        suppressed = False
        while self._stack:
            entry: Any = self._stack.pop()
            kind: Any = entry[0]
            obj: Any = entry[1]
            try:
                if kind == "acm":
                    if await obj.__aexit__(
                            type(pending)
                            if pending is not None else None,
                            pending, tb):
                        pending = None
                        suppressed = True
                elif kind == "cm":
                    if obj.__exit__(
                            type(pending)
                            if pending is not None else None,
                            pending, tb):
                        pending = None
                        suppressed = True
                elif kind == "acallback":
                    if await obj(
                            type(pending)
                            if pending is not None else None,
                            pending, tb):
                        pending = None
                        suppressed = True
                elif kind == "afunc":
                    await obj(*entry[2], **entry[3])
                else:
                    obj(*entry[2], **entry[3])
            except BaseException as e:
                pending = e
                suppressed = False
        if pending is not None and pending is not exc:
            raise pending
        return suppressed
'''

_PLATFORM = r'''
# platform subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Values come from os.uname() of the machine running the compiled
# program (so a cross-compiled binary reports its target), except
# python_version()/python_version_tuple(), which report the
# compiler host's Python version (sys.version_info), and
# python_implementation(), which is "pyaot".  processor() mirrors
# machine(); architecture() linkage is unknown ("").
import os
import sys
from typing import Any


class _UnameResult:
    def __init__(self, system: str, node: str, release: str,
                 version: str, machine: str):
        self.system = system
        self.node = node
        self.release = release
        self.version = version
        self.machine = machine
        self.processor = machine

    def _values(self) -> Any:
        return [self.system, self.node, self.release,
                self.version, self.machine, self.processor]

    def __iter__(self):
        for v in self._values():
            yield v

    def __len__(self) -> int:
        return 6

    def __getitem__(self, index: int) -> Any:
        return self._values()[index]

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, (list, tuple)):
            return self._values() == list(other)
        return NotImplemented

    def __repr__(self) -> str:
        return ("uname_result(system=" + repr(self.system) +
                ", node=" + repr(self.node) +
                ", release=" + repr(self.release) +
                ", version=" + repr(self.version) +
                ", machine=" + repr(self.machine) +
                ", processor=" + repr(self.processor) + ")")


def uname() -> Any:
    u: Any = os.uname()
    return _UnameResult(u[0], u[1], u[2], u[3], u[4])


def system() -> str:
    return os.uname()[0]


def node() -> str:
    return os.uname()[1]


def release() -> str:
    return os.uname()[2]


def version() -> str:
    return os.uname()[3]


def machine() -> str:
    return os.uname()[4]


def processor() -> str:
    return os.uname()[4]


def platform(aliased: bool = False, terse: bool = False) -> str:
    u: Any = os.uname()
    if terse:
        return u[0] + "-" + u[2] + "-" + u[4]
    return u[0] + "-" + u[2] + "-" + u[3] + "-" + u[4]


def system_alias(system_name: str, release_name: str,
                 version_name: str) -> Any:
    return (system_name, release_name, version_name)


def architecture(executable: Any = None, bits: str = "",
                 linkage: str = "") -> Any:
    if not bits:
        bits = "64bit" if sys.maxsize > 2 ** 32 else "32bit"
    return (bits, linkage)


def python_version() -> str:
    v: Any = sys.version_info
    return str(v[0]) + "." + str(v[1]) + "." + str(v[2])


def python_version_tuple() -> Any:
    v: Any = sys.version_info
    return (str(v[0]), str(v[1]), str(v[2]))


def python_implementation() -> str:
    return "pyaot"


def python_compiler() -> str:
    return ""


def python_branch() -> str:
    return ""


def python_revision() -> str:
    return ""


def python_build() -> Any:
    return ("", "")


def libc_ver(executable: Any = None, lib: str = "",
             version: str = "") -> Any:
    return (lib, version)


def win32_ver(release_name: str = "", version_name: str = "",
              csd: str = "", ptype: str = "") -> Any:
    return (release_name, version_name, csd, ptype)


def mac_ver(release_name: str = "", versioninfo: Any = None,
            machine_name: str = "") -> Any:
    if versioninfo is None:
        versioninfo = ("", "", "")
    return (release_name, versioninfo, machine_name)


def java_ver(release_name: str = "", vendor: str = "",
             vminfo: Any = None, osinfo: Any = None) -> Any:
    if vminfo is None:
        vminfo = ("", "", "")
    if osinfo is None:
        osinfo = ("", "", "")
    return (release_name, vendor, vminfo, osinfo)


def freedesktop_os_release() -> Any:
    result: Any = {}
    try:
        with open("/etc/os-release") as f:
            for line in f:
                line = line.strip()
                if "=" in line:
                    key, _, value = line.partition("=")
                    result[key] = value.strip('"')
    except OSError:
        pass
    return result
'''

_BINASCII = r'''
# binascii subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
from typing import Any


class Error(ValueError):
    pass


_HEX = "0123456789abcdef"
_B64 = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "abcdefghijklmnopqrstuvwxyz0123456789+/")


def _as_bytes(data: Any) -> Any:
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    raise TypeError(
        "a bytes-like object is required, not '" +
        type(data).__name__ + "'")


def hexlify(data: Any, sep: Any = None,
            bytes_per_sep: int = 1) -> bytes:
    raw: Any = _as_bytes(data)
    if sep is not None:
        if isinstance(sep, str):
            sep_bytes: Any = sep.encode()
        else:
            sep_bytes = _as_bytes(sep)
        if len(sep_bytes) != 1:
            raise ValueError("sep must be length 1.")
        if bytes_per_sep == 0:
            raise ValueError("bytes_per_sep must not be zero")
    parts: Any = []
    for i in range(len(raw)):
        b: int = raw[i]
        parts.append(_HEX[b >> 4] + _HEX[b & 15])
    if sep is None:
        return "".join(parts).encode()
    step = bytes_per_sep
    groups: Any = []
    if step > 0:
        for i in range(0, len(parts), step):
            groups.append("".join(parts[i:i + step]))
    else:
        step = -step
        rest = len(parts) % step
        if rest:
            groups.append("".join(parts[:rest]))
        for i in range(rest, len(parts), step):
            groups.append("".join(parts[i:i + step]))
    return sep_bytes.join(
        [g.encode() for g in groups])


def b2a_hex(data: Any, sep: Any = None,
            bytes_per_sep: int = 1) -> bytes:
    return hexlify(data, sep, bytes_per_sep)


def _hex_value(c: int) -> int:
    if 48 <= c <= 57:
        return c - 48
    if 97 <= c <= 102:
        return c - 87
    if 65 <= c <= 70:
        return c - 55
    return -1


def unhexlify(data: Any) -> bytes:
    if isinstance(data, str):
        raw: Any = data.encode()
    else:
        raw = _as_bytes(data)
    if len(raw) % 2 != 0:
        raise Error("Odd-length string")
    out: Any = bytearray()
    for i in range(0, len(raw), 2):
        hi = _hex_value(raw[i])
        lo = _hex_value(raw[i + 1])
        if hi < 0 or lo < 0:
            raise Error("Non-hexadecimal digit found")
        out.append(hi * 16 + lo)
    return bytes(out)


def a2b_hex(data: Any) -> bytes:
    return unhexlify(data)


def b2a_base64(data: Any, *, newline: bool = True) -> bytes:
    raw: Any = _as_bytes(data)
    parts: Any = []
    for i in range(0, len(raw), 3):
        chunk: Any = raw[i:i + 3]
        n = len(chunk)
        value = chunk[0] << 16
        if n > 1:
            value |= chunk[1] << 8
        if n > 2:
            value |= chunk[2]
        parts.append(_B64[(value >> 18) & 63])
        parts.append(_B64[(value >> 12) & 63])
        parts.append(_B64[(value >> 6) & 63] if n > 1 else "=")
        parts.append(_B64[value & 63] if n > 2 else "=")
    result = "".join(parts)
    if newline:
        result += "\n"
    return result.encode()


def a2b_base64(data: Any, *, strict_mode: bool = False) -> bytes:
    if isinstance(data, str):
        raw: Any = data.encode()
    else:
        raw = _as_bytes(data)
    values: Any = []
    padding = 0
    for i in range(len(raw)):
        c: int = raw[i]
        if c == 61:  # =
            padding += 1
            continue
        if padding:
            if strict_mode:
                raise Error("Excess data after padding")
            break
        index = _B64.find(chr(c))
        if index >= 0:
            values.append(index)
        elif strict_mode and c not in (10, 13):
            raise Error("Only base64 data is allowed")
    if strict_mode and padding > 2:
        raise Error("Excess data after padding")
    out: Any = bytearray()
    for i in range(0, len(values) - 3, 4):
        value = (values[i] << 18) | (values[i + 1] << 12) | \
            (values[i + 2] << 6) | values[i + 3]
        out.append((value >> 16) & 255)
        out.append((value >> 8) & 255)
        out.append(value & 255)
    rest = len(values) % 4
    if rest == 1:
        raise Error("Invalid base64-encoded string: number of "
                    "data characters (1) cannot be 1 more than a "
                    "multiple of 4")
    if rest >= 2:
        tail: Any = values[len(values) - rest:]
        value = tail[0] << 18 | tail[1] << 12
        out.append((value >> 16) & 255)
        if rest == 3:
            value |= tail[2] << 6
            out.append((value >> 8) & 255)
    return bytes(out)


_CRC_TABLE: Any = []


def _crc_table() -> Any:
    if not _CRC_TABLE:
        for i in range(256):
            crc = i
            for _ in range(8):
                if crc & 1:
                    crc = (crc >> 1) ^ 0xEDB88320
                else:
                    crc >>= 1
            _CRC_TABLE.append(crc)
    return _CRC_TABLE


def crc32(data: Any, value: int = 0) -> int:
    raw: Any = _as_bytes(data)
    table: Any = _crc_table()
    crc = (value ^ 0xFFFFFFFF) & 0xFFFFFFFF
    for i in range(len(raw)):
        crc = table[(crc ^ raw[i]) & 255] ^ (crc >> 8)
    return (crc ^ 0xFFFFFFFF) & 0xFFFFFFFF


def a2b_qp(data: Any, header: bool = False) -> bytes:
    if isinstance(data, str):
        raw: Any = data.encode()
    else:
        raw = _as_bytes(data)
    out: Any = bytearray()
    i = 0
    while i < len(raw):
        c: int = raw[i]
        if c == 61 and i + 2 < len(raw) + 1 and i + 2 <= len(raw) - 1:
            hi = _hex_value(raw[i + 1])
            lo = _hex_value(raw[i + 2])
            if hi >= 0 and lo >= 0:
                out.append(hi * 16 + lo)
                i += 3
                continue
        if c == 61 and i + 1 < len(raw) and raw[i + 1] in (10, 13):
            i += 2
            if i < len(raw) and raw[i - 1] == 13 and \
                    raw[i] == 10:
                i += 1
            continue
        if header and c == 95:
            out.append(32)
        else:
            out.append(c)
        i += 1
    return bytes(out)


def b2a_qp(data: Any, quotetabs: bool = False,
           istext: bool = True, header: bool = False) -> bytes:
    raw: Any = _as_bytes(data)
    parts: Any = []
    for i in range(len(raw)):
        c: int = raw[i]
        if c == 10 and istext:
            parts.append("\n")
        elif c == 32 and header:
            parts.append("_")
        elif 33 <= c <= 126 and c != 61 and \
                not (header and c == 95):
            parts.append(chr(c))
        elif c in (9, 32) and not quotetabs:
            parts.append(chr(c))
        else:
            parts.append("=" + _HEX[c >> 4].upper() +
                         _HEX[c & 15].upper())
    return "".join(parts).encode()
'''

_SECRETS = r'''
# secrets subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  All randomness comes
# from os.urandom (/dev/urandom); nothing is faked.
import os
from typing import Any

DEFAULT_ENTROPY = 32


def token_bytes(nbytes: Any = None) -> bytes:
    if nbytes is None:
        nbytes = DEFAULT_ENTROPY
    return os.urandom(nbytes)


def token_hex(nbytes: Any = None) -> str:
    return token_bytes(nbytes).hex()


def token_urlsafe(nbytes: Any = None) -> str:
    raw: Any = token_bytes(nbytes)
    alphabet = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                "abcdefghijklmnopqrstuvwxyz0123456789-_")
    parts: Any = []
    for i in range(0, len(raw), 3):
        chunk: Any = raw[i:i + 3]
        n = len(chunk)
        value = chunk[0] << 16
        if n > 1:
            value |= chunk[1] << 8
        if n > 2:
            value |= chunk[2]
        parts.append(alphabet[(value >> 18) & 63])
        parts.append(alphabet[(value >> 12) & 63])
        if n > 1:
            parts.append(alphabet[(value >> 6) & 63])
        if n > 2:
            parts.append(alphabet[value & 63])
    return "".join(parts)


def randbits(k: int) -> int:
    if k < 0:
        raise ValueError("number of bits must be non-negative")
    if k == 0:
        return 0
    nbytes = (k + 7) // 8
    value = int.from_bytes(os.urandom(nbytes), "little")
    return value >> (nbytes * 8 - k)


def randbelow(n: int) -> int:
    if n <= 0:
        raise ValueError("Upper bound must be positive.")
    k = n.bit_length()
    r = randbits(k)
    while r >= n:
        r = randbits(k)
    return r


def choice(seq: Any) -> Any:
    if len(seq) == 0:
        raise IndexError("Cannot choose from an empty sequence")
    return seq[randbelow(len(seq))]


def compare_digest(a: Any, b: Any) -> bool:
    if isinstance(a, str) and isinstance(b, str):
        if not all(ord(c) < 128 for c in a) or \
                not all(ord(c) < 128 for c in b):
            raise TypeError(
                "comparing strings with non-ASCII characters "
                "is not supported")
        left: Any = a.encode()
        right: Any = b.encode()
    elif isinstance(a, (bytes, bytearray)) and \
            isinstance(b, (bytes, bytearray)):
        left = bytes(a)
        right = bytes(b)
    else:
        raise TypeError(
            "unsupported operand types(s) or combination of "
            "types: '" + type(a).__name__ + "' and '" +
            type(b).__name__ + "'")
    if len(left) != len(right):
        return False
    result = 0
    for i in range(len(left)):
        result |= left[i] ^ right[i]
    return result == 0


class SystemRandom:
    """random.Random-compatible subset backed by os.urandom."""

    def random(self) -> float:
        return int.from_bytes(os.urandom(7), "little") / \
            float(1 << 56)

    def getrandbits(self, k: int) -> int:
        return randbits(k)

    def randrange(self, *args: list[Any]) -> int:
        if len(args) == 1:
            start, stop, step = 0, args[0], 1
        elif len(args) == 2:
            start, stop, step = args[0], args[1], 1
        elif len(args) == 3:
            start, stop, step = args[0], args[1], args[2]
        else:
            raise TypeError(
                "randrange expected at most 3 arguments")
        if step == 0:
            raise ValueError("zero step for randrange()")
        width = stop - start
        if step > 0:
            count = (width + step - 1) // step
        else:
            count = (width + step + 1) // step
        if count <= 0:
            raise ValueError("empty range for randrange()")
        return start + step * randbelow(count)

    def randint(self, a: int, b: int) -> int:
        return self.randrange(a, b + 1)

    def choice(self, seq: Any) -> Any:
        return choice(seq)

    def shuffle(self, x: Any) -> None:
        for i in range(len(x) - 1, 0, -1):
            j = randbelow(i + 1)
            x[i], x[j] = x[j], x[i]

    def seed(self, a: Any = None, version: int = 2) -> None:
        return None
'''

_COPY = r'''
# copy subset (embedded pyaot shim, standalone only; under --ffi
# the real stdlib module is used).
#
# Supported: atomic values (None/bool/int/float/complex/str/bytes/
# type/function values), list, dict, set, frozenset, tuple,
# bytearray, and user-class instances via __copy__/__deepcopy__ or
# __dict__ state copied into a fresh instance created with
# __new__ (no __init__ call).  __reduce_ex__/__getstate__/
# __setstate__ protocols are not honored.  Shallow copy of a user
# instance shares attribute values except that typed container
# fields may be re-materialized on assignment (pyaot field slots),
# so mutating a shared list field through the copy may not be
# visible through the original.  Deepcopy preserves shared
# references and cycles through the memo.
from typing import Any


class Error(Exception):
    pass


_dispatch_table: Any = {}


def _is_atomic(obj: Any) -> bool:
    return obj is None or isinstance(
        obj, (bool, int, float, complex, str, bytes, type))


def copy(x: Any) -> Any:
    if _is_atomic(x):
        return x
    cls: Any = type(x)
    copier: Any = getattr(x, "__copy__", None)
    if copier is not None:
        return x.__copy__()
    if isinstance(x, list):
        return list(x)
    if isinstance(x, dict):
        return dict(x)
    if isinstance(x, (set, frozenset)):
        return cls(x)
    if isinstance(x, tuple):
        return tuple(x)
    if isinstance(x, bytearray):
        return bytearray(x)
    y: Any = cls.__new__(cls)
    state: Any = vars(x)
    for k in state:
        setattr(y, k, getattr(x, k))
    return y


def deepcopy(x: Any, memo: Any = None) -> Any:
    if memo is None:
        memo: Any = {}
    return _deepcopy(x, memo)


def _deepcopy(x: Any, memo: Any) -> Any:
    if _is_atomic(x):
        return x
    key = id(x)
    if key in memo:
        return memo[key]
    cls: Any = type(x)
    copier: Any = getattr(x, "__deepcopy__", None)
    if copier is not None:
        result: Any = x.__deepcopy__(memo)
        memo[key] = result
        return result
    if isinstance(x, list):
        y_list: Any = []
        memo[key] = y_list
        for item in x:
            y_list.append(_deepcopy(item, memo))
        return y_list
    if isinstance(x, dict):
        y_dict: Any = {}
        memo[key] = y_dict
        for k in x:
            y_dict[_deepcopy(k, memo)] = _deepcopy(x[k], memo)
        return y_dict
    if isinstance(x, (set, frozenset)):
        items: Any = []
        for item in x:
            items.append(_deepcopy(item, memo))
        y_set: Any = cls(items)
        memo[key] = y_set
        return y_set
    if isinstance(x, tuple):
        items_t: Any = []
        for item in x:
            items_t.append(_deepcopy(item, memo))
        y_tuple: Any = tuple(items_t)
        memo[key] = y_tuple
        return y_tuple
    if isinstance(x, bytearray):
        y_bytes: Any = bytearray(x)
        memo[key] = y_bytes
        return y_bytes
    y: Any = cls.__new__(cls)
    memo[key] = y
    state: Any = vars(x)
    for k in state:
        setattr(y, k, _deepcopy(getattr(x, k), memo))
    return y
'''

_TYPES = r'''
# types subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# SimpleNamespace, ModuleType (including subclassing),
# MappingProxyType and DynamicClassAttribute are real.
# NoneType/EllipsisType/NotImplementedType are the actual type
# objects.  FunctionType/MethodType/CodeType and friends are
# placeholder classes: isinstance(fn, types.FunctionType) is
# False for native functions in standalone programs (use
# callable() or type(fn).__name__ == "function").  new_class /
# prepare_class raise TypeError standalone (dynamic class
# creation needs --ffi).
from typing import Any


class SimpleNamespace:
    def __init__(self, **kwargs: dict[str, Any]):
        for k in kwargs:
            setattr(self, k, kwargs[k])

    def __repr__(self) -> str:
        state: Any = vars(self)
        parts: Any = []
        for k in state:
            parts.append(k + "=" + repr(state[k]))
        return "namespace(" + ", ".join(parts) + ")"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, SimpleNamespace):
            return vars(self) == vars(other)
        return NotImplemented

    def __ne__(self, other: Any) -> bool:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result


class ModuleType:
    def __init__(self, name: str, doc: Any = None):
        self.__name__: Any = name
        self.__doc__: Any = doc
        self.__package__: Any = ""
        self.__loader__: Any = None
        self.__spec__: Any = None
        self.__file__: Any = None
        self.__cached__: Any = None

    def __repr__(self) -> str:
        return "<module '" + self.__name__ + "'>"


class MappingProxyType:
    def __init__(self, mapping: Any):
        self._mapping: Any = mapping

    def __getitem__(self, key: Any) -> Any:
        return self._mapping[key]

    def __contains__(self, key: Any) -> bool:
        return key in self._mapping

    def __iter__(self):
        for k in self._mapping:
            yield k

    def __len__(self) -> int:
        return len(self._mapping)

    def __repr__(self) -> str:
        return "mappingproxy(" + repr(self._mapping) + ")"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, MappingProxyType):
            return self._mapping == other._mapping
        return self._mapping == other

    def get(self, key: Any, default: Any = None) -> Any:
        return self._mapping.get(key, default)

    def keys(self) -> Any:
        return self._mapping.keys()

    def items(self) -> Any:
        return self._mapping.items()

    def values(self) -> Any:
        return self._mapping.values()

    def copy(self) -> Any:
        return dict(self._mapping)


class DynamicClassAttribute:
    def __init__(self, fget: Any, fset: Any = None,
                 fdel: Any = None, doc: Any = None):
        self.fget: Any = fget
        self.fset: Any = fset
        self.fdel: Any = fdel
        self.__doc__: Any = doc if doc is not None else \
            getattr(fget, "__doc__", None)

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        if self.fget is None:
            raise AttributeError("unreadable attribute")
        return self.fget(obj)

    def __set__(self, obj: Any, value: Any) -> None:
        if self.fset is None:
            raise AttributeError("can't set attribute")
        self.fset(obj, value)

    def __delete__(self, obj: Any) -> None:
        if self.fdel is None:
            raise AttributeError("can't delete attribute")
        self.fdel(obj)

    def setter(self, fset: Any) -> Any:
        return DynamicClassAttribute(
            self.fget, fset, self.fdel, self.__doc__)

    def deleter(self, fdel: Any) -> Any:
        return DynamicClassAttribute(
            self.fget, self.fset, fdel, self.__doc__)


NoneType: Any = type(None)
EllipsisType: Any = type(Ellipsis)
NotImplementedType: Any = type(NotImplemented)


class _PlaceholderType:
    def __init__(self, *args: list[Any],
                 **keywords: dict[str, Any]):
        raise TypeError(
            type(self).__name__ +
            " cannot be instantiated in pyaot standalone "
            "programs")


class FunctionType(_PlaceholderType):
    pass


LambdaType: Any = FunctionType


class BuiltinFunctionType(_PlaceholderType):
    pass


BuiltinMethodType: Any = BuiltinFunctionType


class MethodType(_PlaceholderType):
    pass


class CodeType(_PlaceholderType):
    pass


class CellType(_PlaceholderType):
    pass


class TracebackType(_PlaceholderType):
    pass


class FrameType(_PlaceholderType):
    pass


class GetSetDescriptorType(_PlaceholderType):
    pass


class MemberDescriptorType(_PlaceholderType):
    pass


class WrapperDescriptorType(_PlaceholderType):
    pass


class MethodWrapperType(_PlaceholderType):
    pass


class MethodDescriptorType(_PlaceholderType):
    pass


class ClassMethodDescriptorType(_PlaceholderType):
    pass


class CoroutineType(_PlaceholderType):
    pass


class AsyncGeneratorType(_PlaceholderType):
    pass


class GeneratorType(_PlaceholderType):
    pass


class UnionType(_PlaceholderType):
    pass


def new_class(name: str, bases: Any = (), kwds: Any = None,
              exec_body: Any = None) -> Any:
    raise TypeError(
        "types.new_class is not supported in pyaot standalone "
        "programs (use --ffi)")


def prepare_class(name: str, bases: Any = (),
                  kwds: Any = None) -> Any:
    raise TypeError(
        "types.prepare_class is not supported in pyaot "
        "standalone programs (use --ffi)")


def resolve_bases(bases: Any) -> Any:
    return list(bases)
'''

_MIMETYPES = r'''
# mimetypes subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  The built-in table
# covers common extensions; init() does not read system
# mime.types files (pass files=... to read explicit files).
from typing import Any

_TYPES_MAP = {
    '.3g2': 'audio/3gpp2',
    '.3gp': 'audio/3gpp',
    '.7z': 'application/x-7z-compressed',
    '.a': 'text/vnd.a',
    '.aac': 'audio/aac',
    '.ai': 'application/postscript',
    '.aif': 'audio/x-aiff',
    '.aifc': 'audio/x-aiff',
    '.aiff': 'audio/x-aiff',
    '.amr': 'audio/AMR',
    '.apk': 'application/vnd.android.package-archive',
    '.apng': 'image/apng',
    '.asf': 'application/vnd.ms-asf',
    '.ass': 'audio/aac',
    '.atom': 'application/atom+xml',
    '.au': 'audio/basic',
    '.avi': 'video/x-msvideo',
    '.avif': 'image/avif',
    '.awb': 'audio/AMR-WB',
    '.bat': 'application/x-msdos-program',
    '.bib': 'text/x-bibtex',
    '.bin': 'application/octet-stream',
    '.bmp': 'image/bmp',
    '.c': 'text/x-csrc',
    '.cab': 'application/vnd.ms-cab-compressed',
    '.cda': 'application/x-cdf',
    '.class': 'application/java-vm',
    '.cls': 'text/x-tex',
    '.com': 'application/x-msdos-program',
    '.cpp': 'text/x-c++src',
    '.css': 'text/css',
    '.csv': 'text/csv',
    '.dae': 'model/vnd.collada+xml',
    '.dart': 'application/vnd.dart',
    '.deb': 'application/vnd.debian.binary-package',
    '.diff': 'text/x-diff',
    '.dll': 'application/x-msdos-program',
    '.dmg': 'application/x-apple-diskimage',
    '.doc': 'application/msword',
    '.docm': 'application/vnd.ms-word.document.macroEnabled.12',
    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    '.dotm': 'application/vnd.ms-word.template.macroEnabled.12',
    '.dotx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.template',
    '.dvi': 'application/x-dvi',
    '.eml': 'message/rfc822',
    '.eot': 'application/vnd.ms-fontobject',
    '.eps': 'application/postscript',
    '.epub': 'application/epub+zip',
    '.exe': 'application/x-msdos-program',
    '.flac': 'audio/flac',
    '.flv': 'video/x-flv',
    '.gif': 'image/gif',
    '.glb': 'model/gltf-binary',
    '.gltf': 'model/gltf+json',
    '.gz': 'application/gzip',
    '.h': 'text/x-chdr',
    '.heic': 'image/heic',
    '.heif': 'image/heif',
    '.hpp': 'text/x-c++hdr',
    '.hs': 'text/x-haskell',
    '.htm': 'text/html',
    '.html': 'text/html',
    '.ico': 'image/vnd.microsoft.icon',
    '.ics': 'text/calendar',
    '.iso': 'application/x-iso9660-image',
    '.jar': 'application/java-archive',
    '.java': 'text/x-java',
    '.jfif': 'image/jpeg',
    '.jpe': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.jpg': 'image/jpeg',
    '.jpgm': 'image/jpm',
    '.jpm': 'image/jpm',
    '.js': 'text/javascript',
    '.json': 'application/json',
    '.key': 'application/pgp-keys',
    '.latex': 'application/x-latex',
    '.lhs': 'text/x-literate-haskell',
    '.lzh': 'application/x-lzh',
    '.m3u': 'audio/mpegurl',
    '.m3u8': 'application/vnd.apple.mpegurl',
    '.m4a': 'audio/mp4',
    '.m4s': 'video/iso.segment',
    '.m4v': 'video/mp4',
    '.mbox': 'application/mbox',
    '.md': 'text/markdown',
    '.mdb': 'application/msaccess',
    '.mid': 'audio/sp-midi',
    '.midi': 'audio/midi',
    '.mj2': 'video/mj2',
    '.mjp2': 'video/mj2',
    '.mjs': 'text/javascript',
    '.mkv': 'video/x-matroska',
    '.mmf': 'application/vnd.smaf',
    '.mov': 'video/quicktime',
    '.mp3': 'audio/mpeg',
    '.mp4': 'video/mp4',
    '.mpeg': 'video/mpeg',
    '.mpg': 'video/mpeg',
    '.msi': 'application/x-msi',
    '.mts': 'model/vnd.mts',
    '.mxf': 'application/mxf',
    '.nsf': 'application/vnd.lotus-notes',
    '.numbers': 'application/vnd.apple.numbers',
    '.o': 'application/x-object',
    '.obj': 'model/obj',
    '.odb': 'application/vnd.oasis.opendocument.base',
    '.odc': 'application/vnd.oasis.opendocument.chart',
    '.odf': 'application/vnd.oasis.opendocument.formula',
    '.odg': 'application/vnd.oasis.opendocument.graphics',
    '.odi': 'application/vnd.oasis.opendocument.image',
    '.odp': 'application/vnd.oasis.opendocument.presentation',
    '.ods': 'application/vnd.oasis.opendocument.spreadsheet',
    '.odt': 'application/vnd.oasis.opendocument.text',
    '.oga': 'audio/ogg',
    '.ogg': 'audio/ogg',
    '.ogv': 'video/ogg',
    '.ogx': 'application/ogg',
    '.opus': 'audio/ogg',
    '.otf': 'font/otf',
    '.oxt': 'application/vnd.openofficeorg.extension',
    '.pages': 'application/vnd.apple.pages',
    '.patch': 'text/x-diff',
    '.pbm': 'image/x-portable-bitmap',
    '.pdf': 'application/pdf',
    '.pgm': 'image/x-portable-graymap',
    '.pkg': 'application/vnd.apple.installer+xml',
    '.pl': 'text/x-perl',
    '.pls': 'audio/x-scpls',
    '.pm': 'text/x-perl',
    '.png': 'image/png',
    '.pnm': 'image/x-portable-anymap',
    '.potm': 'application/vnd.ms-powerpoint.template.macroEnabled.12',
    '.potx': 'application/vnd.openxmlformats-officedocument.presentationml.template',
    '.ppam': 'application/vnd.ms-powerpoint.addin.macroEnabled.12',
    '.ppm': 'image/x-portable-pixmap',
    '.ppsm': 'application/vnd.ms-powerpoint.slideshow.macroEnabled.12',
    '.ppsx': 'application/vnd.openxmlformats-officedocument.presentationml.slideshow',
    '.ppt': 'application/vnd.ms-powerpoint',
    '.pptm': 'application/vnd.ms-powerpoint.presentation.macroEnabled.12',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.ps': 'application/postscript',
    '.psd': 'image/vnd.adobe.photoshop',
    '.py': 'text/x-python',
    '.ra': 'audio/x-pn-realaudio',
    '.ram': 'audio/x-pn-realaudio',
    '.rar': 'application/vnd.rar',
    '.rb': 'application/x-ruby',
    '.rdf': 'application/rdf+xml',
    '.rm': 'audio/x-pn-realaudio',
    '.rpm': 'application/x-redhat-package-manager',
    '.rs': 'application/rls-services+xml',
    '.rss': 'application/x-rss+xml',
    '.rtf': 'application/rtf',
    '.scala': 'text/x-scala',
    '.sh': 'text/x-sh',
    '.shtml': 'text/html',
    '.skp': 'application/vnd.koan',
    '.sldm': 'application/vnd.ms-powerpoint.slide.macroEnabled.12',
    '.sldx': 'application/vnd.openxmlformats-officedocument.presentationml.slide',
    '.snd': 'audio/basic',
    '.so': 'application/octet-stream',
    '.spx': 'audio/ogg',
    '.sql': 'application/sql',
    '.sqlite': 'application/vnd.sqlite3',
    '.sqlite3': 'application/vnd.sqlite3',
    '.srt': 'text/plain',
    '.stl': 'model/stl',
    '.sty': 'text/x-tex',
    '.svg': 'image/svg+xml',
    '.svgz': 'image/svg+xml',
    '.tar': 'application/x-tar',
    '.tex': 'text/x-tex',
    '.tif': 'image/tiff',
    '.tiff': 'image/tiff',
    '.ts': 'text/vnd.trolltech.linguist',
    '.tsv': 'text/tab-separated-values',
    '.ttf': 'font/ttf',
    '.ttml': 'application/ttml+xml',
    '.txt': 'text/plain',
    '.usdz': 'model/vnd.usdz+zip',
    '.vcf': 'text/vcard',
    '.viv': 'video/vnd.vivo',
    '.vtt': 'text/vtt',
    '.wad': 'application/x-doom',
    '.wasm': 'application/wasm',
    '.wav': 'audio/x-wav',
    '.webm': 'video/webm',
    '.webp': 'image/webp',
    '.wma': 'audio/x-ms-wma',
    '.wmv': 'video/x-ms-wmv',
    '.woff': 'font/woff',
    '.woff2': 'font/woff2',
    '.xbm': 'image/x-xbitmap',
    '.xcf': 'image/x-xcf',
    '.xhtml': 'application/xhtml+xml',
    '.xlam': 'application/vnd.ms-excel.addin.macroEnabled.12',
    '.xls': 'application/vnd.ms-excel',
    '.xlsb': 'application/vnd.ms-excel.sheet.binary.macroEnabled.12',
    '.xlsm': 'application/vnd.ms-excel.sheet.macroEnabled.12',
    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    '.xltm': 'application/vnd.ms-excel.template.macroEnabled.12',
    '.xltx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.template',
    '.xml': 'application/xml',
    '.xpm': 'image/x-xpixmap',
    '.xspf': 'application/xspf+xml',
    '.xz': 'application/x-xz',
    '.yaml': 'application/yaml',
    '.yml': 'application/yaml',
    '.zip': 'application/zip',
    '.zst': 'application/zstd',
}
_COMMON_TYPES = {'.jpg': 'image/jpg', '.mid': 'audio/midi', '.midi': 'audio/midi', '.pct': 'image/pict', '.pic': 'image/pict', '.pict': 'image/pict', '.rtf': 'application/rtf', '.webp': 'image/webp', '.xul': 'text/xul'}


encodings_map: Any = {
    ".gz": "gzip",
    ".Z": "compress",
    ".bz2": "bzip2",
    ".xz": "xz",
    ".br": "br",
}

suffix_map: Any = {
    ".svgz": ".svg.gz",
    ".tgz": ".tar.gz",
    ".taz": ".tar.gz",
    ".tz": ".tar.gz",
    ".tbz2": ".tar.bz2",
    ".txz": ".tar.xz",
}

types_map: Any = {}
common_types: Any = {}
inited = False


def _split_ext(path: str) -> Any:
    slash = max(path.rfind("/"), path.rfind("\\"))
    dot = path.rfind(".")
    if dot > slash:
        return path[:dot], path[dot:]
    return path, ""


class MimeTypes:
    def __init__(self, filenames: Any = None, strict: bool = True):
        self.strict = strict
        self.types_map: Any = dict(_TYPES_MAP)
        self.common_types: Any = dict(_COMMON_TYPES)
        self.encodings_map: Any = dict(encodings_map)
        self.suffix_map: Any = dict(suffix_map)
        if filenames:
            for name in filenames:
                self.read(name)

    def read(self, filename: str) -> None:
        with open(filename) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts: Any = line.split()
                if len(parts) < 2:
                    continue
                mime_type: Any = parts[0]
                for ext in parts[1:]:
                    self.types_map["." + ext] = mime_type

    def add_type(self, mime_type: str, ext: str,
                 strict: bool = True) -> None:
        if strict:
            self.types_map[ext] = mime_type
        else:
            self.common_types[ext] = mime_type

    def guess_type(self, url: Any, strict: bool = True) -> Any:
        if hasattr(url, "__fspath__"):
            url = url.__fspath__()
        url = str(url)
        base, ext = _split_ext(url)
        if ext.lower() in self.suffix_map:
            url = base + self.suffix_map[ext.lower()]
            base, ext = _split_ext(url)
        encoding: Any = None
        ext_lower = ext.lower()
        if ext_lower in self.encodings_map:
            encoding = self.encodings_map[ext_lower]
            base, ext = _split_ext(base)
            ext_lower = ext.lower()
        if ext_lower in self.types_map:
            return self.types_map[ext_lower], encoding
        if not strict and ext_lower in self.common_types:
            return self.common_types[ext_lower], encoding
        return None, encoding

    def guess_all_extensions(self, mime_type: str,
                             strict: bool = True) -> Any:
        result: Any = []
        for ext in self.types_map:
            if self.types_map[ext] == mime_type:
                result.append(ext)
        if not strict:
            for ext in self.common_types:
                if self.common_types[ext] == mime_type and \
                        ext not in result:
                    result.append(ext)
        return result

    def guess_extension(self, mime_type: str,
                        strict: bool = True) -> Any:
        extensions: Any = self.guess_all_extensions(
            mime_type, strict)
        if not extensions:
            return None
        return extensions[0]


_db: Any = None


def init(files: Any = None) -> None:
    global _db, types_map, common_types, inited
    _db = MimeTypes(files)
    types_map = _db.types_map
    common_types = _db.common_types
    inited = True


def _get_db() -> Any:
    if _db is None:
        init()
    return _db


def guess_type(url: Any, strict: bool = True) -> Any:
    return _get_db().guess_type(url, strict)


def guess_all_extensions(mime_type: str,
                         strict: bool = True) -> Any:
    return _get_db().guess_all_extensions(mime_type, strict)


def guess_extension(mime_type: str, strict: bool = True) -> Any:
    return _get_db().guess_extension(mime_type, strict)


def add_type(mime_type: str, ext: str,
             strict: bool = True) -> None:
    _get_db().add_type(mime_type, ext, strict)


def read_mime_types(file: str) -> Any:
    result: Any = MimeTypes()
    try:
        result.read(file)
    except OSError:
        return None
    return result.types_map
'''


_SOCKET = r'''
# socket subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Real POSIX sockets via the native _pyaot_io fd layer: TCP/UDP
# over IPv4/IPv6 and AF_UNIX stream/datagram sockets, DNS
# resolution in connect/bind (getaddrinfo), timeouts via
# SO_RCVTIMEO/SO_SNDTIMEO, non-blocking mode via os.set_blocking.
# Limits: no TLS (ssl module is not shimmed), no ancillary data
# (sendmsg/recvmsg), getsockopt only for int options set through
# setsockopt in this process, getaddrinfo returns a single
# resolved address.  POSIX only (Windows raises OSError ENOSYS
# from the native layer).
import os
import sys
from typing import Any

import _pyaot_io

AF_UNSPEC = 0
AF_UNIX = 1
AF_INET = 2
if sys.platform == "darwin":
    AF_INET6 = 30
    SOL_SOCKET = 65535
    SO_REUSEADDR = 4
    SO_KEEPALIVE = 8
    SO_BROADCAST = 32
    SO_LINGER = 128
    SO_RCVBUF = 4098
    SO_SNDBUF = 4097
    SO_ERROR = 4103
    SO_TYPE = 4104
else:
    AF_INET6 = 10
    SOL_SOCKET = 1
    SO_REUSEADDR = 2
    SO_KEEPALIVE = 9
    SO_BROADCAST = 6
    SO_LINGER = 13
    SO_RCVBUF = 8
    SO_SNDBUF = 7
    SO_ERROR = 4
    SO_TYPE = 3
SOCK_STREAM = 1
SOCK_DGRAM = 2
SOCK_RAW = 3
IPPROTO_IP = 0
IPPROTO_ICMP = 1
IPPROTO_TCP = 6
IPPROTO_UDP = 17
TCP_NODELAY = 1
SHUT_RD = 0
SHUT_WR = 1
SHUT_RDWR = 2
MSG_PEEK = 2
MSG_WAITALL = 256
AI_PASSIVE = 1
AI_CANONNAME = 2
AI_NUMERICHOST = 4
SOMAXCONN = 128

error = OSError
timeout = TimeoutError
herror = OSError
gaierror = OSError


def gethostname() -> str:
    return _pyaot_io.sock_gethostname()


def gethostbyname(hostname: str) -> str:
    return _pyaot_io.sock_resolve(hostname)


def getaddrinfo(host: Any, port: Any, family: int = 0,
                type: int = 0, proto: int = 0,
                flags: int = 0) -> Any:
    if host is None or host == "":
        address = "0.0.0.0" if family != AF_INET6 else "::"
        fam = family if family else AF_INET
    else:
        address = _pyaot_io.sock_resolve(host)
        fam = AF_INET6 if ":" in address else AF_INET
        if family and family != AF_UNSPEC:
            fam = family
    socktype = type if type else SOCK_STREAM
    return [(fam, socktype, proto, "", (address, int(port or 0)))]


def inet_aton(ip_string: str) -> bytes:
    parts = ip_string.split(".")
    if len(parts) != 4:
        raise OSError("illegal IP address string passed to inet_aton")
    out: Any = []
    for part in parts:
        value = int(part)
        if value < 0 or value > 255:
            raise OSError(
                "illegal IP address string passed to inet_aton")
        out.append(value)
    return bytes(out)


def inet_ntoa(packed_ip: Any) -> str:
    if len(packed_ip) != 4:
        raise OSError("packed IP wrong length for inet_ntoa")
    return (str(packed_ip[0]) + "." + str(packed_ip[1]) + "." +
            str(packed_ip[2]) + "." + str(packed_ip[3]))


def inet_pton(address_family: int, ip_string: str) -> bytes:
    if address_family == AF_INET:
        return inet_aton(ip_string)
    if address_family == AF_INET6:
        # Expand :: and parse hextets (no embedded IPv4 tail).
        text = ip_string
        if "::" in text:
            left, _, right = text.partition("::")
            left_parts = left.split(":") if left else []
            right_parts = right.split(":") if right else []
            missing = 8 - len(left_parts) - len(right_parts)
            if missing < 0:
                raise OSError(
                    "illegal IP address string passed to inet_pton")
            parts = left_parts + ["0"] * missing + right_parts
        else:
            parts = text.split(":")
        if len(parts) != 8:
            raise OSError(
                "illegal IP address string passed to inet_pton")
        out: Any = []
        for part in parts:
            value = int(part, 16)
            if value < 0 or value > 65535:
                raise OSError(
                    "illegal IP address string passed to inet_pton")
            out.append(value >> 8)
            out.append(value & 255)
        return bytes(out)
    raise OSError("unknown address family")


def inet_ntop(address_family: int, packed_ip: Any) -> str:
    if address_family == AF_INET:
        return inet_ntoa(packed_ip)
    if address_family == AF_INET6:
        if len(packed_ip) != 16:
            raise OSError("packed IP wrong length for inet_ntop")
        groups: Any = []
        for i in range(0, 16, 2):
            groups.append(format(
                (packed_ip[i] << 8) | packed_ip[i + 1], "x"))
        return ":".join(groups)
    raise OSError("unknown address family")


def _split_address(address: Any, family: int) -> Any:
    if family == AF_UNIX:
        if isinstance(address, bytes):
            return (address.decode(), 0)
        return (str(address), 0)
    host = address[0]
    port = int(address[1])
    return (str(host), port)


class _SocketFile:
    """Buffered binary reader/writer over a socket (makefile)."""

    def __init__(self, sock: Any, mode: str):
        self._sock: Any = sock
        self._mode = mode
        self._buf: Any = b""
        self._closed = False

    def readable(self) -> bool:
        return "r" in self._mode

    def writable(self) -> bool:
        return "w" in self._mode

    def read(self, size: int = -1) -> bytes:
        if size is None or size < 0:
            chunks: Any = [self._buf]
            self._buf = b""
            while True:
                chunk = self._sock.recv(65536)
                if not chunk:
                    break
                chunks.append(chunk)
            return b"".join(chunks)
        while len(self._buf) < size:
            chunk = self._sock.recv(65536)
            if not chunk:
                break
            self._buf = self._buf + chunk
        result = self._buf[:size]
        self._buf = self._buf[size:]
        return result

    def readline(self, size: int = -1) -> bytes:
        while b"\n" not in self._buf:
            chunk = self._sock.recv(65536)
            if not chunk:
                break
            self._buf = self._buf + chunk
            if size >= 0 and len(self._buf) >= size:
                break
        index = self._buf.find(b"\n")
        if index < 0:
            end = len(self._buf)
        else:
            end = index + 1
        if size >= 0 and end > size:
            end = size
        result = self._buf[:end]
        self._buf = self._buf[end:]
        return result

    def readlines(self, hint: int = -1) -> Any:
        lines: Any = []
        total = 0
        while True:
            line = self.readline()
            if not line:
                break
            lines.append(line)
            total += len(line)
            if hint > 0 and total >= hint:
                break
        return lines

    def write(self, data: Any) -> int:
        if isinstance(data, str):
            data = data.encode()
        self._sock.sendall(data)
        return len(data)

    def writelines(self, lines: Any) -> None:
        for line in lines:
            self.write(line)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        self._closed = True

    @property
    def closed(self) -> bool:
        return self._closed

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> bytes:
        line = self.readline()
        if not line:
            raise StopIteration
        return line


class socket:
    def __init__(self, family: int = AF_INET,
                 type: int = SOCK_STREAM, proto: int = 0,
                 fileno: Any = None):
        self.family = family
        self.type = type
        self.proto = proto
        self._timeout: Any = None
        self._opts: dict[Any, Any] = {}
        if fileno is None:
            self._fd = _pyaot_io.sock_create(family, type, proto)
        else:
            self._fd = int(fileno)
        self._closed = False

    def fileno(self) -> int:
        return -1 if self._closed else self._fd

    def detach(self) -> int:
        fd = self._fd
        self._closed = True
        return fd

    def dup(self) -> Any:
        new_fd = os.dup(self._fd)
        result: Any = socket(self.family, self.type, self.proto,
                             fileno=new_fd)
        return result

    def bind(self, address: Any) -> None:
        host, port = _split_address(address, self.family)
        _pyaot_io.sock_bind(self._fd, self.family,
                            str(host), int(port))

    def listen(self, backlog: int = SOMAXCONN) -> None:
        _pyaot_io.sock_listen(self._fd, backlog)

    def accept(self) -> Any:
        fd, host, port = _pyaot_io.sock_accept(self._fd)
        conn: Any = socket(self.family, self.type, self.proto,
                           fileno=fd)
        if self.family == AF_UNIX:
            return (conn, host)
        return (conn, (host, port))

    def connect(self, address: Any) -> None:
        host, port = _split_address(address, self.family)
        _pyaot_io.sock_connect(self._fd, self.family,
                               str(host), int(port))

    def connect_ex(self, address: Any) -> int:
        try:
            self.connect(address)
            return 0
        except OSError as e:
            message = str(e)
            # "[Errno N] ..." prefix from the native layer.
            if message.startswith("[Errno "):
                rest = message[7:]
                number = rest.split("]")[0]
                return int(number)
            return 1

    def send(self, data: Any, flags: int = 0) -> int:
        if isinstance(data, str):
            data = data.encode()
        return _pyaot_io.sock_send(self._fd, bytes(data))

    def sendall(self, data: Any, flags: int = 0) -> None:
        if isinstance(data, str):
            data = data.encode()
        view: bytes = bytes(data)
        sent = 0
        while sent < len(view):
            count = _pyaot_io.sock_send(self._fd, view[sent:])
            if count == 0:
                raise ConnectionError("socket connection broken")
            sent += count

    def recv(self, bufsize: int, flags: int = 0) -> bytes:
        return _pyaot_io.sock_recv(self._fd, bufsize)

    def recv_into(self, buffer: Any, nbytes: int = 0,
                  flags: int = 0) -> int:
        size = nbytes if nbytes > 0 else len(buffer)
        data = self.recv(size, flags)
        for i in range(len(data)):
            buffer[i] = data[i]
        return len(data)

    def sendto(self, data: Any, address: Any = None) -> int:
        # Connected UDP / stream fallback: address is honoured by
        # connecting first when given (documented simplification;
        # unconnected datagram sendto to varying peers is not
        # supported).
        if address is not None:
            self.connect(address)
        return self.send(data)

    def recvfrom(self, bufsize: int, flags: int = 0) -> Any:
        data = self.recv(bufsize, flags)
        try:
            peer = self.getpeername()
        except OSError:
            peer = ("", 0)
        return (data, peer)

    def setsockopt(self, level: int, optname: int,
                   value: Any) -> None:
        if isinstance(value, bytes):
            raise OSError(
                "pyaot socket.setsockopt: bytes values not supported")
        _pyaot_io.sock_setsockopt_int(
            self._fd, level, optname, int(value))
        self._opts[(level, optname)] = int(value)

    def getsockopt(self, level: int, optname: int,
                   buflen: int = 0) -> Any:
        return self._opts.get((level, optname), 0)

    def getsockname(self) -> Any:
        host, port = _pyaot_io.sock_getsockname(self._fd)
        if self.family == AF_UNIX:
            return host
        return (host, port)

    def getpeername(self) -> Any:
        host, port = _pyaot_io.sock_getpeername(self._fd)
        if self.family == AF_UNIX:
            return host
        return (host, port)

    def settimeout(self, value: Any) -> None:
        self._timeout = value
        if value is None:
            os.set_blocking(self._fd, True)
            _pyaot_io.sock_settimeout(self._fd, -1.0)
        elif value == 0:
            os.set_blocking(self._fd, False)
        else:
            os.set_blocking(self._fd, True)
            _pyaot_io.sock_settimeout(self._fd, float(value))

    def gettimeout(self) -> Any:
        return self._timeout

    def setblocking(self, flag: bool) -> None:
        self.settimeout(None if flag else 0)

    def getblocking(self) -> bool:
        return os.get_blocking(self._fd)

    def shutdown(self, how: int) -> None:
        _pyaot_io.sock_shutdown(self._fd, how)

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            try:
                os.close(self._fd)
            except OSError:
                pass

    @property
    def closed(self) -> bool:
        return self._closed

    def makefile(self, mode: str = "r", buffering: Any = None,
                 encoding: Any = None, errors: Any = None,
                 newline: Any = None) -> Any:
        if "b" not in mode:
            mode = mode + "b"
        return _SocketFile(self, mode)

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False

    def __repr__(self) -> str:
        return ("<socket.socket fd=" + str(self.fileno()) +
                ", family=" + str(self.family) +
                ", type=" + str(self.type) +
                ", proto=" + str(self.proto) + ">")


def socketpair(family: int = AF_UNIX, type: int = SOCK_STREAM,
               proto: int = 0) -> Any:
    # Real pair via a bound unix socket in /tmp is fragile; use a
    # TCP loopback pair instead (documented: family is ignored,
    # the pair is AF_INET loopback).
    listener: Any = socket(AF_INET, SOCK_STREAM)
    listener.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    client: Any = socket(AF_INET, SOCK_STREAM)
    client.connect(("127.0.0.1", port))
    server, _addr = listener.accept()
    listener.close()
    return (client, server)


def create_connection(address: Any, timeout: Any = None,
                      source_address: Any = None) -> Any:
    host = address[0]
    family = AF_INET6 if ":" in str(host) else AF_INET
    sock: Any = socket(family, SOCK_STREAM)
    if timeout is not None:
        sock.settimeout(timeout)
    if source_address is not None:
        sock.bind(source_address)
    sock.connect(address)
    return sock


def fromfd(fd: int, family: int, type: int,
           proto: int = 0) -> Any:
    new_fd = os.dup(fd)
    result: Any = socket(family, type, proto, fileno=new_fd)
    return result
'''

_SUBPROCESS = r'''
# subprocess subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Real POSIX processes: fork + execve with pipes, an exec-error
# pipe (so a missing program raises FileNotFoundError in the
# parent like CPython), communicate() multiplexed with poll(2),
# timeouts, text mode, env/cwd, shell=True via /bin/sh, stdin/
# stdout/stderr as None/PIPE/DEVNULL/STDOUT/fd/file object,
# start_new_session, preexec_fn, pass_fds, close_fds.
# Limits: POSIX only; bufsize is accepted and ignored (pipes are
# unbuffered at fd level, communicate reads in chunks);
# universal_newlines translates \r\n and \r to \n in text mode;
# encoding defaults to utf-8 (errors="strict" unless given);
# restore_signals resets SIGPIPE/SIGXFZ/SIGXFSZ to SIG_DFL via
# the native layer default (the compiled program does not change
# them, so this is a no-op in practice).  Windows-only kwargs
# (creationflags, startupinfo) raise ValueError if non-default.
import os
import time
from typing import Any

import _pyaot_io

PIPE = -1
STDOUT = -2
DEVNULL = -3


class SubprocessError(Exception):
    pass


class CalledProcessError(SubprocessError):
    def __init__(self, returncode: int, cmd: Any,
                 output: Any = None, stderr: Any = None):
        self.returncode = returncode
        self.cmd = cmd
        self.output = output
        self.stdout = output
        self.stderr = stderr
        super().__init__(str(returncode))

    def __str__(self) -> str:
        if self.returncode is not None and self.returncode < 0:
            names = {1: "SIGHUP", 2: "SIGINT", 3: "SIGQUIT",
                     6: "SIGABRT", 9: "SIGKILL", 11: "SIGSEGV",
                     13: "SIGPIPE", 14: "SIGALRM", 15: "SIGTERM"}
            name = names.get(-self.returncode,
                             str(-self.returncode))
            return ("Command '" + str(self.cmd) +
                    "' died with " + str(name) + ".")
        return ("Command '" + str(self.cmd) +
                "' returned non-zero exit status " +
                str(self.returncode) + ".")


class TimeoutExpired(SubprocessError):
    def __init__(self, cmd: Any, timeout: Any,
                 output: Any = None, stderr: Any = None):
        self.cmd = cmd
        self.timeout = timeout
        self.output = output
        self.stdout = output
        self.stderr = stderr
        super().__init__(str(timeout))

    def __str__(self) -> str:
        return ("Command '" + str(self.cmd) + "' timed out after " +
                str(self.timeout) + " seconds")


class CompletedProcess:
    def __init__(self, args: Any, returncode: int,
                 stdout: Any = None, stderr: Any = None):
        self.args: Any = args
        self.returncode = returncode
        self.stdout: Any = stdout
        self.stderr: Any = stderr

    def check_returncode(self) -> None:
        if self.returncode:
            raise CalledProcessError(
                self.returncode, self.args, self.stdout, self.stderr)

    def __repr__(self) -> str:
        parts = ["args=" + repr(self.args),
                 "returncode=" + repr(self.returncode)]
        if self.stdout is not None:
            parts.append("stdout=" + repr(self.stdout))
        if self.stderr is not None:
            parts.append("stderr=" + repr(self.stderr))
        return "CompletedProcess(" + ", ".join(parts) + ")"


def list2cmdline(seq: Any) -> str:
    # POSIX approximation of CPython's Windows list2cmdline:
    # quote arguments containing whitespace or quotes.
    parts: Any = []
    for arg in seq:
        text = str(arg)
        if text == "" or " " in text or "\t" in text or '"' in text:
            text = '"' + text.replace('"', '\\"') + '"'
        parts.append(text)
    return " ".join(parts)


def _decode(data: Any, text_mode: bool, encoding: str,
            errors: str) -> Any:
    if data is None or not text_mode:
        return data
    result = data.decode(encoding, errors)
    return result.replace("\r\n", "\n").replace("\r", "\n")


def _encode_input(data: Any, text_mode: bool, encoding: str,
                  errors: str) -> Any:
    if data is None:
        return None
    if isinstance(data, str):
        return data.encode(encoding, errors)
    return bytes(data)


class _PipeReader:
    """Binary/text reader over a pipe fd (Popen.stdout/stderr)."""

    def __init__(self, fd: int, text_mode: bool, encoding: str,
                 errors: str):
        self._fd = fd
        self._text = text_mode
        self._encoding = encoding
        self._errors = errors
        self._buf: Any = b""
        self._eof = False
        self._closed = False
        self.name = fd
        self.mode = "r" if text_mode else "rb"

    def fileno(self) -> int:
        return self._fd

    def readable(self) -> bool:
        return True

    def writable(self) -> bool:
        return False

    def _fill(self) -> bool:
        if self._eof:
            return False
        chunk = os.read(self._fd, 65536)
        if not chunk:
            self._eof = True
            return False
        self._buf = self._buf + chunk
        return True

    def _take(self, count: int) -> Any:
        result = self._buf[:count]
        self._buf = self._buf[count:]
        return _decode(result, self._text, self._encoding,
                       self._errors)

    def read(self, size: int = -1) -> Any:
        if size is None or size < 0:
            while self._fill():
                pass
            return self._take(len(self._buf))
        while len(self._buf) < size and self._fill():
            pass
        return self._take(min(size, len(self._buf)))

    def readline(self, size: int = -1) -> Any:
        while b"\n" not in self._buf and self._fill():
            if size >= 0 and len(self._buf) >= size:
                break
        index = self._buf.find(b"\n")
        end = len(self._buf) if index < 0 else index + 1
        if size >= 0 and end > size:
            end = size
        return self._take(end)

    def readlines(self, hint: int = -1) -> Any:
        lines: Any = []
        total = 0
        while True:
            line = self.readline()
            if not line:
                break
            lines.append(line)
            total += len(line)
            if hint > 0 and total >= hint:
                break
        return lines

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            try:
                os.close(self._fd)
            except OSError:
                pass

    @property
    def closed(self) -> bool:
        return self._closed

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> Any:
        line = self.readline()
        if not line:
            raise StopIteration
        return line


class _PipeWriter:
    """Binary/text writer over a pipe fd (Popen.stdin)."""

    def __init__(self, fd: int, text_mode: bool, encoding: str,
                 errors: str):
        self._fd = fd
        self._text = text_mode
        self._encoding = encoding
        self._errors = errors
        self._closed = False
        self.name = fd
        self.mode = "w" if text_mode else "wb"

    def fileno(self) -> int:
        return self._fd

    def readable(self) -> bool:
        return False

    def writable(self) -> bool:
        return True

    def write(self, data: Any) -> int:
        raw = _encode_input(data, self._text, self._encoding,
                            self._errors)
        view: Any = raw
        written = 0
        while written < len(view):
            written += os.write(self._fd, view[written:])
        return len(data)

    def writelines(self, lines: Any) -> None:
        for line in lines:
            self.write(line)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            try:
                os.close(self._fd)
            except OSError:
                pass

    @property
    def closed(self) -> bool:
        return self._closed

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False


def _resolve_program(program: str, env: Any, cwd: Any) -> Any:
    """Return the path to exec, or raise like CPython would."""
    if "/" in program:
        return program
    path_value: Any = None
    if env is not None:
        path_value = env.get("PATH")
    if path_value is None:
        path_value = os.environ.get("PATH", "/usr/bin:/bin")
    path_text: str = str(path_value)
    for entry in path_text.split(":"):
        directory: str = entry if entry else "."
        candidate: str = directory + "/" + program
        if os.access(candidate, os.X_OK) and not os.path.isdir(
                candidate):
            return candidate
    raise FileNotFoundError(
        "[Errno 2] No such file or directory: '" + program + "'")


def _stream_fd(value: Any, what: str) -> Any:
    """(kind, fd) for a stdin/stdout/stderr argument.
    kind: 'inherit' | 'pipe' | 'devnull' | 'stdout' | 'fd'."""
    if value is None:
        return ("inherit", -1)
    if isinstance(value, int):
        if value == PIPE:
            return ("pipe", -1)
        if value == DEVNULL:
            return ("devnull", -1)
        if value == STDOUT:
            if what != "stderr":
                raise ValueError(
                    "STDOUT can only be used for stderr")
            return ("stdout", -1)
        return ("fd", value)
    fileno = getattr(value, "fileno", None)
    if fileno is not None:
        return ("fd", int(fileno()))
    raise ValueError("Invalid " + what + " argument: " +
                     repr(value))


class Popen:
    def __init__(self, args: Any, bufsize: int = -1,
                 executable: Any = None, stdin: Any = None,
                 stdout: Any = None, stderr: Any = None,
                 preexec_fn: Any = None, close_fds: bool = True,
                 shell: bool = False, cwd: Any = None,
                 env: Any = None, universal_newlines: Any = None,
                 startupinfo: Any = None, creationflags: int = 0,
                 restore_signals: bool = True,
                 start_new_session: bool = False,
                 pass_fds: Any = (), text: Any = None,
                 encoding: Any = None, errors: Any = None,
                 umask: int = -1, pipesize: int = -1):
        if creationflags:
            raise ValueError(
                "creationflags is not supported on POSIX")
        if startupinfo is not None:
            raise ValueError(
                "startupinfo is not supported on POSIX")
        self.args: Any = args
        text_mode = bool(text) or bool(universal_newlines) or \
            encoding is not None
        self._text = text_mode
        self._encoding = encoding if encoding else "utf-8"
        self._errors = errors if errors else "strict"
        self.returncode: Any = None
        self.stdin: Any = None
        self.stdout: Any = None
        self.stderr: Any = None
        self._child_created = False

        if shell:
            if isinstance(args, str):
                argv = ["/bin/sh", "-c", args]
            else:
                argv = ["/bin/sh", "-c", str(args[0])]
                for extra in args[1:]:
                    argv.append(str(extra))
            program = executable if executable else "/bin/sh"
        elif isinstance(args, str):
            argv = [args]
            program = executable if executable else args
        else:
            argv = []
            for arg in args:
                argv.append(str(arg))
            if not argv:
                raise ValueError("args must not be empty")
            program = executable if executable else argv[0]
        self._argv: list[str] = argv
        exec_path: str = str(_resolve_program(
            str(program), env, cwd))
        if cwd is not None and not os.path.isdir(str(cwd)):
            raise NotADirectoryError(
                "[Errno 20] Not a directory: '" + str(cwd) + "'")
        if env is None:
            child_env: Any = os.environ.copy()
        else:
            child_env = {}
            for key in env:
                child_env[str(key)] = str(env[key])

        stdin_kind, stdin_fd = _stream_fd(stdin, "stdin")
        stdout_kind, stdout_fd = _stream_fd(stdout, "stdout")
        stderr_kind, stderr_fd = _stream_fd(stderr, "stderr")

        parent_fds: Any = {}
        child_fds: Any = {}
        devnull_fd = -1
        try:
            for what, kind in (("stdin", stdin_kind),
                               ("stdout", stdout_kind),
                               ("stderr", stderr_kind)):
                if kind == "pipe":
                    read_fd, write_fd = os.pipe()
                    if what == "stdin":
                        parent_fds[what] = write_fd
                        child_fds[what] = read_fd
                    else:
                        parent_fds[what] = read_fd
                        child_fds[what] = write_fd
                elif kind == "devnull":
                    if devnull_fd < 0:
                        devnull_fd = os.open(
                            "/dev/null", os.O_RDWR)
                    child_fds[what] = devnull_fd
                elif kind == "fd":
                    child_fds[what] = (stdin_fd if what == "stdin"
                                       else stdout_fd
                                       if what == "stdout"
                                       else stderr_fd)
            err_read, err_write = os.pipe()
            # err_write must close on successful exec (CLOEXEC is
            # the os.pipe default) so the parent read returns EOF.
            pid = os.fork()
            if pid == 0:
                # ---- child ----
                try:
                    os.close(err_read)
                    if start_new_session:
                        os.setsid()
                    if umask >= 0:
                        os.umask(umask)
                    if preexec_fn is not None:
                        preexec_fn()
                    targets = (("stdin", 0), ("stdout", 1),
                               ("stderr", 2))
                    for what, target in targets:
                        if what in child_fds:
                            if int(child_fds[what]) != target:
                                os.dup2(int(child_fds[what]), target)
                        elif what == "stderr" and \
                                stderr_kind == "stdout":
                            os.dup2(1, 2)
                    if close_fds:
                        keep: list[int] = [0, 1, 2, err_write]
                        for fd in pass_fds:
                            keep.append(int(fd))
                        entries: list[str] = []
                        try:
                            entries = os.listdir("/proc/self/fd")
                        except OSError:
                            entries = []
                        for entry in entries:
                            try:
                                fd: int = int(entry)
                            except ValueError:
                                continue
                            if fd not in keep:
                                try:
                                    os.close(fd)
                                except OSError:
                                    pass
                    else:
                        for what in parent_fds:
                            try:
                                os.close(int(parent_fds[what]))
                            except OSError:
                                pass
                    if cwd is not None:
                        os.chdir(str(cwd))
                    argv_typed: list[str] = argv
                    env_typed: dict[str, str] = child_env
                    os.execve(exec_path, argv_typed, env_typed)
                except BaseException as exc:
                    try:
                        message = (type(exc).__name__ + ":" +
                                   str(exc))
                        os.write(err_write, message.encode())
                    except BaseException:
                        pass
                    os._exit(127)
                os._exit(127)
            # ---- parent ----
            self.pid = pid
            self._child_created = True
            os.close(err_write)
            for what in child_fds:
                if int(child_fds[what]) > 2 and \
                        int(child_fds[what]) != devnull_fd:
                    try:
                        os.close(int(child_fds[what]))
                    except OSError:
                        pass
            if devnull_fd >= 0:
                try:
                    os.close(devnull_fd)
                except OSError:
                    pass
            error_data = b""
            while True:
                chunk = os.read(err_read, 4096)
                if not chunk:
                    break
                error_data = error_data + chunk
            os.close(err_read)
            if error_data:
                # Child failed before/at exec: reap and raise.
                self.wait()
                text_error = error_data.decode(
                    "utf-8", "replace")
                name, _, message = text_error.partition(":")
                if name == "FileNotFoundError":
                    raise FileNotFoundError(message)
                if name == "PermissionError":
                    raise PermissionError(message)
                if name == "NotADirectoryError":
                    raise NotADirectoryError(message)
                raise OSError(message)
        except BaseException:
            for what in parent_fds:
                try:
                    os.close(int(parent_fds[what]))
                except OSError:
                    pass
            raise
        if "stdin" in parent_fds:
            self.stdin = _PipeWriter(
                int(parent_fds["stdin"]), text_mode,
                self._encoding, self._errors)
        if "stdout" in parent_fds:
            self.stdout = _PipeReader(
                int(parent_fds["stdout"]), text_mode,
                self._encoding, self._errors)
        if "stderr" in parent_fds:
            self.stderr = _PipeReader(
                int(parent_fds["stderr"]), text_mode,
                self._encoding, self._errors)

    def _decode_status(self, status: int) -> int:
        if status & 0x7f == 0:
            return (status >> 8) & 0xff
        if status & 0x7f != 0x7f:
            return -(status & 0x7f)
        return status

    def poll(self) -> Any:
        if self.returncode is not None:
            return self.returncode
        if not self._child_created:
            return None
        try:
            pid, status = os.waitpid(self.pid, os.WNOHANG)
        except ChildProcessError:
            self.returncode = 0
            return self.returncode
        if pid == 0:
            return None
        self.returncode = self._decode_status(status)
        return self.returncode

    def wait(self, timeout: Any = None) -> int:
        if self.returncode is not None:
            return self.returncode
        if timeout is None:
            try:
                _pid, status = os.waitpid(self.pid, 0)
            except ChildProcessError:
                self.returncode = 0
                return self.returncode
            self.returncode = self._decode_status(status)
            return self.returncode
        deadline = time.monotonic() + float(timeout)
        while True:
            result = self.poll()
            if result is not None:
                return result
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutExpired(self.args, timeout)
            time.sleep(min(remaining, 0.005))

    def send_signal(self, sig: int) -> None:
        if self.poll() is None:
            try:
                os.kill(self.pid, sig)
            except ProcessLookupError:
                pass
            except OSError:
                if self.poll() is None:
                    raise

    def terminate(self) -> None:
        self.send_signal(15)

    def kill(self) -> None:
        self.send_signal(9)

    def communicate(self, input: Any = None,
                    timeout: Any = None) -> Any:
        if self.stdin is not None and input is None and \
                not self.stdin.closed:
            # CPython: communicate() with no input closes stdin
            # only when it would write; with input=None and a
            # stdin pipe it leaves closing to the caller?  In
            # fact communicate() closes stdin if input is None
            # via _communicate's stdin handling when stdin is a
            # pipe and no data: it closes it.  Match that.
            pass
        stdin_data = _encode_input(
            input, self._text, self._encoding, self._errors)
        if input is not None and self.stdin is None:
            raise ValueError(
                "Cannot send input to process without stdin pipe")
        out_chunks: list[bytes] = []
        err_chunks: list[bytes] = []
        out_fd: int = int(self.stdout.fileno()) \
            if self.stdout is not None else -1
        err_fd: int = int(self.stderr.fileno()) \
            if self.stderr is not None else -1
        in_fd: int = int(self.stdin.fileno()) \
            if self.stdin is not None else -1
        # Drain any buffered reader content first.
        if self.stdout is not None and self.stdout._buf:
            out_chunks.append(self.stdout._buf)
            self.stdout._buf = b""
        if self.stderr is not None and self.stderr._buf:
            err_chunks.append(self.stderr._buf)
            self.stderr._buf = b""
        read_fds: list[int] = []
        if out_fd >= 0:
            read_fds.append(out_fd)
        if err_fd >= 0:
            read_fds.append(err_fd)
        write_pending: bytes = bytes(stdin_data) \
            if stdin_data else b""
        write_fds: list[int] = []
        if in_fd >= 0:
            if write_pending:
                write_fds.append(in_fd)
                os.set_blocking(in_fd, False)
            else:
                self.stdin.close()
                in_fd = -1
        for fd in read_fds:
            os.set_blocking(fd, False)
        deadline: Any = None
        if timeout is not None:
            deadline = time.monotonic() + float(timeout)
        try:
            while read_fds or write_fds:
                wait_ms = -1
                if deadline is not None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutExpired(
                            self.args, timeout,
                            _decode(b"".join(out_chunks)
                                    if out_fd >= 0 else None,
                                    self._text, self._encoding,
                                    self._errors),
                            _decode(b"".join(err_chunks)
                                    if err_fd >= 0 else None,
                                    self._text, self._encoding,
                                    self._errors))
                    wait_ms = int(remaining * 1000)
                ready_read, ready_write = _pyaot_io.poll(
                    read_fds, write_fds, wait_ms)
                if not ready_read and not ready_write:
                    if deadline is not None and \
                            time.monotonic() >= deadline:
                        continue
                    if not read_fds and not write_fds:
                        break
                    continue
                for ready_fd in ready_write:
                    fd: int = int(ready_fd)
                    try:
                        count = os.write(fd, write_pending[:65536])
                        write_pending = write_pending[count:]
                    except BlockingIOError:
                        count = 0
                    except BrokenPipeError:
                        write_pending = b""
                    if not write_pending:
                        write_fds = []
                        if self.stdin is not None:
                            self.stdin.close()
                        in_fd = -1
                for ready_fd in ready_read:
                    fd = int(ready_fd)
                    try:
                        chunk: bytes = os.read(fd, 65536)
                    except BlockingIOError:
                        continue
                    if chunk:
                        if fd == out_fd:
                            out_chunks.append(chunk)
                        else:
                            err_chunks.append(chunk)
                    else:
                        read_fds = [f for f in read_fds
                                    if f != fd]
        finally:
            for fd in (out_fd, err_fd):
                if fd >= 0:
                    try:
                        os.set_blocking(fd, True)
                    except OSError:
                        pass
        # Wait for exit (with remaining timeout).
        if deadline is not None:
            remaining = deadline - time.monotonic()
            if remaining <= 0 and self.poll() is None:
                raise TimeoutExpired(
                    self.args, timeout,
                    _decode(b"".join(out_chunks)
                            if out_fd >= 0 else None,
                            self._text, self._encoding,
                            self._errors),
                    _decode(b"".join(err_chunks)
                            if err_fd >= 0 else None,
                            self._text, self._encoding,
                            self._errors))
            self.wait(timeout=max(remaining, 0.0))
        else:
            self.wait()
        if self.stdout is not None:
            self.stdout.close()
        if self.stderr is not None:
            self.stderr.close()
        stdout_data = _decode(
            b"".join(out_chunks) if out_fd >= 0 else None,
            self._text, self._encoding, self._errors)
        stderr_data = _decode(
            b"".join(err_chunks) if err_fd >= 0 else None,
            self._text, self._encoding, self._errors)
        return (stdout_data, stderr_data)

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if self.stdout is not None:
            self.stdout.close()
        if self.stderr is not None:
            self.stderr.close()
        if self.stdin is not None:
            self.stdin.close()
        self.wait()
        return False

    def __repr__(self) -> str:
        return ("<Popen: returncode: " + str(self.returncode) +
                " args: " + repr(self.args) + ">")


def run(args: Any, capture_output: bool = False,
        timeout: Any = None, check: bool = False,
        input: Any = None, stdin: Any = None,
        stdout: Any = None, stderr: Any = None,
        shell: bool = False, cwd: Any = None, env: Any = None,
        text: Any = None, encoding: Any = None,
        errors: Any = None, universal_newlines: Any = None,
        executable: Any = None, bufsize: int = -1,
        preexec_fn: Any = None, close_fds: bool = True,
        restore_signals: bool = True,
        start_new_session: bool = False, pass_fds: Any = (),
        umask: int = -1) -> Any:
    if capture_output:
        if stdout is not None or stderr is not None:
            raise ValueError(
                "stdout and stderr arguments may not be used "
                "with capture_output")
        stdout = PIPE
        stderr = PIPE
    if input is not None and stdin is not None:
        raise ValueError(
            "stdin and input arguments may not both be used")
    if input is not None:
        stdin = PIPE
    process: Any = Popen(
        args, bufsize=bufsize, executable=executable, stdin=stdin,
        stdout=stdout, stderr=stderr, preexec_fn=preexec_fn,
        close_fds=close_fds, shell=shell, cwd=cwd, env=env,
        universal_newlines=universal_newlines,
        restore_signals=restore_signals,
        start_new_session=start_new_session, pass_fds=pass_fds,
        text=text, encoding=encoding, errors=errors, umask=umask)
    try:
        out, err = process.communicate(input, timeout=timeout)
    except TimeoutExpired as exc:
        process.kill()
        out, err = process.communicate()
        raise TimeoutExpired(
            process.args, timeout, output=out, stderr=err)
    except BaseException:
        process.kill()
        process.wait()
        raise
    result: Any = CompletedProcess(
        process.args, process.returncode, out, err)
    if check:
        result.check_returncode()
    return result


def call(args: Any, timeout: Any = None, shell: bool = False,
         cwd: Any = None, env: Any = None, stdin: Any = None,
         stdout: Any = None, stderr: Any = None,
         executable: Any = None, bufsize: int = -1,
         preexec_fn: Any = None, close_fds: bool = True,
         restore_signals: bool = True,
         start_new_session: bool = False,
         pass_fds: Any = ()) -> int:
    process: Any = Popen(
        args, bufsize=bufsize, executable=executable, stdin=stdin,
        stdout=stdout, stderr=stderr, preexec_fn=preexec_fn,
        close_fds=close_fds, shell=shell, cwd=cwd, env=env,
        restore_signals=restore_signals,
        start_new_session=start_new_session, pass_fds=pass_fds)
    try:
        return process.wait(timeout=timeout)
    except TimeoutExpired:
        process.kill()
        process.wait()
        raise


def check_call(args: Any, timeout: Any = None,
               shell: bool = False, cwd: Any = None,
               env: Any = None, stdin: Any = None,
               stdout: Any = None, stderr: Any = None,
               executable: Any = None, bufsize: int = -1,
               preexec_fn: Any = None, close_fds: bool = True,
               restore_signals: bool = True,
               start_new_session: bool = False,
               pass_fds: Any = ()) -> int:
    result = call(
        args, timeout=timeout, shell=shell, cwd=cwd, env=env,
        stdin=stdin, stdout=stdout, stderr=stderr,
        executable=executable, bufsize=bufsize,
        preexec_fn=preexec_fn, close_fds=close_fds,
        restore_signals=restore_signals,
        start_new_session=start_new_session, pass_fds=pass_fds)
    if result:
        raise CalledProcessError(result, args)
    return result


def check_output(args: Any, timeout: Any = None,
                 shell: bool = False, cwd: Any = None,
                 env: Any = None, stdin: Any = None,
                 stderr: Any = None, executable: Any = None,
                 bufsize: int = -1, preexec_fn: Any = None,
                 close_fds: bool = True,
                 restore_signals: bool = True,
                 start_new_session: bool = False,
                 pass_fds: Any = (), text: Any = None,
                 encoding: Any = None, errors: Any = None,
                 universal_newlines: Any = None,
                 input: Any = None) -> Any:
    if input is not None and stdin is not None:
        raise ValueError(
            "stdin and input arguments may not both be used")
    if input is not None:
        stdin = PIPE
    process: Any = Popen(
        args, bufsize=bufsize, executable=executable, stdin=stdin,
        stdout=PIPE, stderr=stderr, preexec_fn=preexec_fn,
        close_fds=close_fds, shell=shell, cwd=cwd, env=env,
        universal_newlines=universal_newlines,
        restore_signals=restore_signals,
        start_new_session=start_new_session, pass_fds=pass_fds,
        text=text, encoding=encoding, errors=errors)
    try:
        out, err = process.communicate(input, timeout=timeout)
    except TimeoutExpired:
        process.kill()
        out, err = process.communicate()
        raise TimeoutExpired(
            process.args, timeout, output=out, stderr=err)
    if process.returncode:
        raise CalledProcessError(
            process.returncode, process.args, output=out,
            stderr=err)
    return out


def getoutput(cmd: str) -> str:
    result: Any = run(cmd, shell=True, stdout=PIPE,
                      stderr=STDOUT, text=True)
    output = result.stdout
    if output.endswith("\n"):
        output = output[:-1]
    return output


def getstatusoutput(cmd: str) -> Any:
    result: Any = run(cmd, shell=True, stdout=PIPE,
                      stderr=STDOUT, text=True)
    output = result.stdout
    if output.endswith("\n"):
        output = output[:-1]
    return (result.returncode, output)
'''

_HTTP = r'''
# http package (embedded pyaot shim): see http.cookies /
# http.server / http.client / http.cookiejar.
from typing import Any


class HTTPStatus:
    CONTINUE = 100
    SWITCHING_PROTOCOLS = 101
    PROCESSING = 102
    EARLY_HINTS = 103
    OK = 200
    CREATED = 201
    ACCEPTED = 202
    NON_AUTHORITATIVE_INFORMATION = 203
    NO_CONTENT = 204
    RESET_CONTENT = 205
    PARTIAL_CONTENT = 206
    MULTI_STATUS = 207
    ALREADY_REPORTED = 208
    IM_USED = 226
    MULTIPLE_CHOICES = 300
    MOVED_PERMANENTLY = 301
    FOUND = 302
    SEE_OTHER = 303
    NOT_MODIFIED = 304
    USE_PROXY = 305
    TEMPORARY_REDIRECT = 307
    PERMANENT_REDIRECT = 308
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    PAYMENT_REQUIRED = 402
    FORBIDDEN = 403
    NOT_FOUND = 404
    METHOD_NOT_ALLOWED = 405
    NOT_ACCEPTABLE = 406
    PROXY_AUTHENTICATION_REQUIRED = 407
    REQUEST_TIMEOUT = 408
    CONFLICT = 409
    GONE = 410
    LENGTH_REQUIRED = 411
    PRECONDITION_FAILED = 412
    REQUEST_ENTITY_TOO_LARGE = 413
    REQUEST_URI_TOO_LONG = 414
    UNSUPPORTED_MEDIA_TYPE = 415
    REQUESTED_RANGE_NOT_SATISFIABLE = 416
    EXPECTATION_FAILED = 417
    IM_A_TEAPOT = 418
    MISDIRECTED_REQUEST = 421
    UNPROCESSABLE_ENTITY = 422
    LOCKED = 423
    FAILED_DEPENDENCY = 424
    TOO_EARLY = 425
    UPGRADE_REQUIRED = 426
    PRECONDITION_REQUIRED = 428
    TOO_MANY_REQUESTS = 429
    REQUEST_HEADER_FIELDS_TOO_LARGE = 431
    UNAVAILABLE_FOR_LEGAL_REASONS = 451
    INTERNAL_SERVER_ERROR = 500
    NOT_IMPLEMENTED = 501
    BAD_GATEWAY = 502
    SERVICE_UNAVAILABLE = 503
    GATEWAY_TIMEOUT = 504
    HTTP_VERSION_NOT_SUPPORTED = 505
    VARIANT_ALSO_NEGOTIATES = 506
    INSUFFICIENT_STORAGE = 507
    LOOP_DETECTED = 508
    NOT_EXTENDED = 511
    NETWORK_AUTHENTICATION_REQUIRED = 511

    _phrases = {
        200: "OK", 201: "Created", 204: "No Content",
        301: "Moved Permanently", 302: "Found",
        304: "Not Modified", 400: "Bad Request",
        401: "Unauthorized", 403: "Forbidden",
        404: "Not Found", 405: "Method Not Allowed",
        500: "Internal Server Error", 501: "Not Implemented",
        502: "Bad Gateway", 503: "Service Unavailable",
    }

    def __init__(self, value: int):
        self._value = int(value)

    @property
    def value(self) -> int:
        return self._value

    @property
    def phrase(self) -> str:
        return self._phrases.get(self._value, "")

    @property
    def name(self) -> str:
        names = {200: "OK", 201: "Created", 204: "No Content",
                 301: "Moved Permanently", 302: "Found",
                 404: "Not Found",
                 500: "Internal Server Error"}
        return names.get(self._value, str(self._value))

    def __int__(self) -> int:
        return self._value

    def __eq__(self, other: Any) -> bool:
        return int(other) == self._value

    def __repr__(self) -> str:
        return "<HTTPStatus." + self.name + ": " + \
            str(self._value) + ">"


class HTTPMethod:
    CONNECT = "CONNECT"
    DELETE = "DELETE"
    GET = "GET"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"
    PATCH = "PATCH"
    POST = "POST"
    PUT = "PUT"
    TRACE = "TRACE"
'''

_HTTP_COOKIES = r'''
# http.cookies subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# SimpleCookie/Morsel with CPython-compatible parsing and
# output for the common cases: quoted values, reserved
# attributes (expires/path/domain/max-age/secure/httponly/
# samesite/comment/version), octal-escaped values on output.
# Limits: value quoting uses CPython's _quote rules for the
# characters it escapes; exotic malformed headers may parse
# slightly differently.
import time
from typing import Any


class CookieError(Exception):
    pass


_RESERVED = {
    "expires": "expires",
    "path": "Path",
    "comment": "Comment",
    "domain": "Domain",
    "max-age": "Max-Age",
    "secure": "Secure",
    "httponly": "HttpOnly",
    "version": "Version",
    "samesite": "SameSite",
    "partitioned": "Partitioned",
}

_LEGAL_KEY_CHARS = (
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789!#$%&'*+-.^_`|~")


def _is_legal_key(key: str) -> bool:
    if not key:
        return False
    for ch in key:
        if ch not in _LEGAL_KEY_CHARS:
            return False
    return True


def _quote(value: str) -> str:
    # CPython http.cookies._quote: quote when the value contains
    # characters outside the legal set, octal-escaping them.
    needs_quote = False
    for ch in value:
        if ch not in _LEGAL_KEY_CHARS and ch not in ":/":
            needs_quote = True
            break
    if not needs_quote:
        return value
    parts: Any = ['"']
    for ch in value:
        if ch in '"\\':
            parts.append("\\" + ch)
        elif ord(ch) < 32 or ord(ch) > 126:
            parts.append("\\" + format(ord(ch), "03o"))
        else:
            parts.append(ch)
    parts.append('"')
    return "".join(parts)


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        inner = value[1:-1]
        parts: Any = []
        i = 0
        while i < len(inner):
            ch = inner[i]
            if ch == "\\" and i + 1 < len(inner):
                nxt = inner[i + 1]
                if nxt in "01234567" and i + 3 < len(inner) + 1:
                    digits = inner[i + 1:i + 4]
                    if len(digits) == 3 and digits.isdigit():
                        parts.append(chr(int(digits, 8)))
                        i += 4
                        continue
                parts.append(nxt)
                i += 2
            else:
                parts.append(ch)
                i += 1
        return "".join(parts)
    return value


class Morsel:
    def __init__(self):
        self._key = ""
        self._value = ""
        self._coded_value = ""
        self._attrs: dict[str, Any] = {}

    @property
    def key(self) -> str:
        return self._key

    @property
    def value(self) -> str:
        return self._value

    @property
    def coded_value(self) -> str:
        return self._coded_value

    def set(self, key: str, value: str, coded_value: str) -> None:
        if not _is_legal_key(key):
            raise CookieError("Illegal key value: " + repr(key))
        self._key = key
        self._value = value
        self._coded_value = coded_value

    def isReservedKey(self, key: str) -> bool:
        return key.lower() in _RESERVED

    def __setitem__(self, key: str, value: Any) -> None:
        lower = key.lower()
        if lower not in _RESERVED:
            raise CookieError("Invalid attribute: " + repr(key))
        self._attrs[lower] = value

    def __getitem__(self, key: str) -> Any:
        return self._attrs.get(key.lower(), "")

    def __delitem__(self, key: str) -> None:
        del self._attrs[key.lower()]

    def get(self, key: str, default: Any = None) -> Any:
        return self._attrs.get(key.lower(), default)

    def keys(self) -> Any:
        return list(self._attrs.keys())

    def items(self) -> Any:
        return list(self._attrs.items())

    def __contains__(self, key: str) -> bool:
        return key.lower() in self._attrs

    def _format_expires(self, value: Any) -> str:
        if isinstance(value, (int, float)):
            when = time.gmtime(time.time() + float(value))
            return time.strftime(
                "%a, %d %b %Y %H:%M:%S GMT", when)
        return str(value)

    def output(self, attrs: Any = None, header: str = "Set-Cookie:",
               sep: str = "\r\n") -> str:
        parts: Any = [header + " " + self._key + "=" +
                      self._coded_value]
        keys = sorted(self._attrs.keys(),
                      key=lambda k: _RESERVED[k])
        for key in keys:
            if attrs is not None and key not in attrs:
                continue
            value = self._attrs[key]
            name = _RESERVED[key]
            if value is True or value == "":
                if key in ("secure", "httponly", "partitioned"):
                    parts.append(name)
                else:
                    parts.append(name + "=")
            elif key == "expires":
                parts.append(name + "=" +
                             self._format_expires(value))
            elif key == "max-age":
                parts.append(name + "=" + str(int(value)))
            else:
                parts.append(name + "=" + str(value))
        return "; ".join(parts)

    def js_output(self, attrs: Any = None) -> str:
        raw = self.output(attrs, header="")
        encoded_parts: Any = []
        for ch in raw.strip():
            if ch.isalnum() or ch in "-_.!~*'()":
                encoded_parts.append(ch)
            else:
                encoded_parts.append(
                    "%" + format(ord(ch), "02X"))
        encoded = "".join(encoded_parts)
        return ("\n        <script type=\"text/javascript\">\n"
                "        <!-- begin hiding\n"
                "        document.cookie = decodeURIComponent(\""
                + encoded + "\");\n"
                "        // end hiding -->\n"
                "        </script>\n        ")

    def __repr__(self) -> str:
        return "<Morsel: " + self.output(header="").strip() + ">"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Morsel):
            return (self._key == other._key and
                    self._value == other._value and
                    self._attrs == other._attrs)
        return NotImplemented


class SimpleCookie:
    def __init__(self, input: Any = None):
        self._dict: dict[str, Any] = {}
        if input is not None:
            self.load(input)

    def __getitem__(self, key: str) -> Any:
        return self._dict[key]

    def __setitem__(self, key: str, value: Any) -> None:
        morsel: Any = Morsel()
        text = str(value)
        morsel.set(key, text, _quote(text))
        self._dict[key] = morsel

    def __delitem__(self, key: str) -> None:
        del self._dict[key]

    def __contains__(self, key: str) -> bool:
        return key in self._dict

    def __len__(self) -> int:
        return len(self._dict)

    def __iter__(self) -> Any:
        for key in list(self._dict.keys()):
            yield key

    def get(self, key: str, default: Any = None) -> Any:
        return self._dict.get(key, default)

    def keys(self) -> Any:
        return list(self._dict.keys())

    def values(self) -> Any:
        return list(self._dict.values())

    def items(self) -> Any:
        return list(self._dict.items())

    def load(self, rawdata: Any) -> None:
        if isinstance(rawdata, dict):
            for key in rawdata:
                self[key] = rawdata[key]
            return
        if isinstance(rawdata, bytes):
            rawdata = rawdata.decode("utf-8", "replace")
        text = str(rawdata)
        # Split on ';' but not inside double quotes.
        segments: Any = []
        current: Any = []
        in_quotes = False
        escaped = False
        for ch in text:
            if escaped:
                current.append(ch)
                escaped = False
            elif ch == "\\" and in_quotes:
                current.append(ch)
                escaped = True
            elif ch == '"':
                in_quotes = not in_quotes
                current.append(ch)
            elif ch == ";" and not in_quotes:
                segments.append("".join(current))
                current = []
            else:
                current.append(ch)
        segments.append("".join(current))
        current_morsel: Any = None
        for segment in segments:
            segment = segment.strip()
            if not segment:
                continue
            if "=" in segment:
                key, _, value = segment.partition("=")
                key = key.strip()
                value = value.strip()
            else:
                key = segment
                value = ""
            lower = key.lower()
            if lower in _RESERVED and current_morsel is not None:
                if lower in ("secure", "httponly", "partitioned"):
                    current_morsel[lower] = True
                else:
                    current_morsel[lower] = _unquote(value)
                continue
            if not _is_legal_key(key):
                current_morsel = None
                continue
            morsel: Any = Morsel()
            morsel.set(key, _unquote(value), value)
            self._dict[key] = morsel
            current_morsel = morsel

    def output(self, attrs: Any = None, header: str = "Set-Cookie:",
               sep: str = "\r\n") -> str:
        lines: Any = []
        for key in self._dict:
            lines.append(self._dict[key].output(attrs, header))
        return sep.join(lines)

    def js_output(self, attrs: Any = None) -> str:
        lines: Any = []
        for key in self._dict:
            lines.append(self._dict[key].js_output(attrs))
        return "\n".join(lines)

    def __repr__(self) -> str:
        return "<SimpleCookie: " + self.output(
            header="").replace("\r\n", "; ") + ">"
'''

_HTTP_COOKIEJAR = r'''
# http.cookiejar subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# Cookie + CookieJar with domain/path/secure/expiry matching
# for add_cookie_header()/extract_cookies() against objects
# with the urllib.request.Request interface used by g4f
# (full_url, get_header, add_unredirected_header, host).
# Limits: no Netscape/Mozilla file formats (save/load raise
# NotImplementedError), DefaultCookiePolicy checks are the
# common domain/path rules only.
import time
from typing import Any
from urllib.parse import urlparse


class LoadError(OSError):
    pass


class Cookie:
    def __init__(self, version: Any, name: str, value: Any,
                 port: Any, port_specified: bool, domain: str,
                 domain_specified: bool,
                 domain_initial_dot: bool, path: str,
                 path_specified: bool, secure: bool,
                 expires: Any, discard: bool, comment: Any,
                 comment_url: Any, rest: Any, rfc2109: bool = False):
        self.version = version
        self.name = name
        self.value = value
        self.port = port
        self.port_specified = port_specified
        self.domain = domain
        self.domain_specified = domain_specified
        self.domain_initial_dot = domain_initial_dot
        self.path = path
        self.path_specified = path_specified
        self.secure = secure
        self.expires = expires
        self.discard = discard
        self.comment = comment
        self.comment_url = comment_url
        self._rest: dict[str, Any] = dict(rest) if rest else {}
        self.rfc2109 = rfc2109

    def is_expired(self, now: Any = None) -> bool:
        if self.expires is None:
            return False
        if now is None:
            now = time.time()
        return self.expires <= now

    def has_nonstandard_attr(self, name: str) -> bool:
        return name in self._rest

    def get_nonstandard_attr(self, name: str,
                             default: Any = None) -> Any:
        return self._rest.get(name, default)

    def set_nonstandard_attr(self, name: str, value: Any) -> None:
        self._rest[name] = value

    def __repr__(self) -> str:
        return ("<Cookie " + self.name + "=" + str(self.value) +
                " for " + self.domain + self.path + ">")


class CookiePolicy:
    def __init__(self, blocked_domains: Any = None,
                 allowed_domains: Any = None):
        self.blocked_domains: Any = blocked_domains
        self.allowed_domains: Any = allowed_domains

    def domain_return_ok(self, domain: str,
                         request: Any) -> bool:
        if self.blocked_domains:
            for blocked in self.blocked_domains:
                if domain.endswith(blocked):
                    return False
        if self.allowed_domains is not None:
            for allowed in self.allowed_domains:
                if domain.endswith(allowed):
                    return True
            return False
        return True

    def path_return_ok(self, path: str, request: Any) -> bool:
        return True

    def set_ok(self, cookie: Any, request: Any) -> bool:
        return not cookie.is_expired()

    def return_ok(self, cookie: Any, request: Any) -> bool:
        return not cookie.is_expired()

    def netscape(self) -> bool:
        return True

    def rfc2965(self) -> bool:
        return False

    def hide_cookie2(self, request: Any) -> bool:
        return True


class DefaultCookiePolicy(CookiePolicy):
    pass


def _domain_match(host: str, domain: str) -> bool:
    host = host.lower()
    domain = domain.lower()
    if host == domain:
        return True
    if domain.startswith("."):
        return host.endswith(domain)
    return host.endswith("." + domain)


def _path_match(request_path: str, cookie_path: str) -> bool:
    if not request_path:
        request_path = "/"
    if request_path == cookie_path:
        return True
    if request_path.startswith(cookie_path):
        if cookie_path.endswith("/"):
            return True
        rest = request_path[len(cookie_path):]
        return rest.startswith("/")
    return False


class CookieJar:
    def __init__(self, policy: Any = None):
        self._cookies: list[Any] = []
        self._policy: Any = policy if policy is not None \
            else DefaultCookiePolicy()

    def set_policy(self, policy: Any) -> None:
        self._policy = policy

    def set_cookie(self, cookie: Any) -> None:
        self._cookies = [
            c for c in self._cookies
            if not (c.name == cookie.name and
                    c.domain == cookie.domain and
                    c.path == cookie.path)]
        if not cookie.is_expired():
            self._cookies.append(cookie)

    def set_cookie_if_ok(self, cookie: Any, request: Any) -> None:
        if self._policy.set_ok(cookie, request):
            self.set_cookie(cookie)

    def __iter__(self) -> Any:
        for cookie in list(self._cookies):
            yield cookie

    def __len__(self) -> int:
        return len(self._cookies)

    def clear(self, domain: Any = None, path: Any = None,
              name: Any = None) -> None:
        kept: Any = []
        for cookie in self._cookies:
            if domain is not None and cookie.domain != domain:
                kept.append(cookie)
            elif path is not None and cookie.path != path:
                kept.append(cookie)
            elif name is not None and cookie.name != name:
                kept.append(cookie)
        self._cookies = kept

    def clear_expired_cookies(self) -> None:
        self._cookies = [c for c in self._cookies
                         if not c.is_expired()]

    def _cookies_for_request(self, request: Any) -> Any:
        url = getattr(request, "full_url", "")
        parsed: Any = urlparse(url)
        host = parsed.hostname or ""
        path = parsed.path or "/"
        scheme = parsed.scheme or "http"
        result: Any = []
        for cookie in self._cookies:
            if cookie.is_expired():
                continue
            if cookie.secure and scheme != "https":
                continue
            if not _domain_match(host, cookie.domain):
                continue
            if not _path_match(path, cookie.path):
                continue
            if not self._policy.return_ok(cookie, request):
                continue
            result.append(cookie)
        return sorted(result, key=lambda c: -len(c.path))

    def add_cookie_header(self, request: Any) -> None:
        cookies = self._cookies_for_request(request)
        if not cookies:
            return
        header = "; ".join(
            c.name + "=" + str(c.value) for c in cookies)
        add = getattr(request, "add_unredirected_header", None)
        if add is not None:
            add("Cookie", header)

    def extract_cookies(self, response: Any,
                        request: Any) -> None:
        headers = getattr(response, "headers", None)
        if headers is None:
            info = getattr(response, "info", None)
            headers = info() if info is not None else None
        if headers is None:
            return
        get_all = getattr(headers, "get_all", None)
        if get_all is not None:
            set_cookies = get_all("Set-Cookie") or []
        else:
            single = headers.get("Set-Cookie")
            set_cookies = [single] if single else []
        url = getattr(request, "full_url", "")
        parsed: Any = urlparse(url)
        host = parsed.hostname or ""
        for header in set_cookies:
            cookie = _parse_set_cookie(header, host, parsed.path)
            if cookie is not None:
                self.set_cookie_if_ok(cookie, request)

    def make_cookies(self, response: Any, request: Any) -> Any:
        before = list(self._cookies)
        self.extract_cookies(response, request)
        return [c for c in self._cookies if c not in before]

    def save(self, filename: Any = None,
             ignore_discard: bool = False,
             ignore_expires: bool = False) -> None:
        raise NotImplementedError(
            "pyaot http.cookiejar: file formats not supported")

    def load(self, filename: Any = None,
             ignore_discard: bool = False,
             ignore_expires: bool = False) -> None:
        raise NotImplementedError(
            "pyaot http.cookiejar: file formats not supported")

    def revert(self, filename: Any = None,
               ignore_discard: bool = False,
               ignore_expires: bool = False) -> None:
        raise NotImplementedError(
            "pyaot http.cookiejar: file formats not supported")


class FileCookieJar(CookieJar):
    pass


class MozillaCookieJar(FileCookieJar):
    pass


class LWPCookieJar(FileCookieJar):
    pass


def _parse_set_cookie(header: str, host: str,
                      request_path: str) -> Any:
    segments = header.split(";")
    first = segments[0].strip()
    if "=" not in first:
        return None
    name, _, value = first.partition("=")
    name = name.strip()
    value = value.strip().strip('"')
    domain = host
    domain_specified = False
    path = "/"
    if request_path and "/" in request_path:
        path = request_path[:request_path.rfind("/") + 1] or "/"
    secure = False
    expires: Any = None
    rest: Any = {}
    for segment in segments[1:]:
        segment = segment.strip()
        if not segment:
            continue
        if "=" in segment:
            key, _, attr_value = segment.partition("=")
            key = key.strip().lower()
            attr_value = attr_value.strip()
        else:
            key = segment.lower()
            attr_value = None
        if key == "domain" and attr_value:
            domain = attr_value
            domain_specified = True
        elif key == "path" and attr_value:
            path = attr_value
        elif key == "secure":
            secure = True
        elif key == "httponly":
            rest["HttpOnly"] = None
        elif key == "max-age" and attr_value:
            try:
                expires = time.time() + int(attr_value)
            except ValueError:
                pass
        elif key == "expires" and attr_value:
            expires = _parse_cookie_date(attr_value)
        else:
            rest[key] = attr_value
    return Cookie(
        version=0, name=name, value=value, port=None,
        port_specified=False, domain=domain,
        domain_specified=domain_specified,
        domain_initial_dot=domain.startswith("."),
        path=path, path_specified=True, secure=secure,
        expires=expires, discard=expires is None, comment=None,
        comment_url=None, rest=rest, rfc2109=False)


_MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5,
           "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10,
           "nov": 11, "dec": 12}


def _parse_cookie_date(text: str) -> Any:
    # "Wed, 21 Oct 2015 07:28:00 GMT" and common variants.
    cleaned = text.replace(",", " ").replace("-", " ")
    parts = cleaned.split()
    day: Any = None
    month: Any = None
    year: Any = None
    hour = 0
    minute = 0
    second = 0
    for part in parts:
        lower = part.lower()[:3]
        if lower in _MONTHS:
            month = _MONTHS[lower]
        elif ":" in part:
            fields = part.split(":")
            if len(fields) == 3:
                hour = int(fields[0])
                minute = int(fields[1])
                second = int(fields[2])
        elif part.isdigit():
            value = int(part)
            if value > 31:
                year = value
            elif day is None:
                day = value
            else:
                year = value
    if day is None or month is None or year is None:
        return None
    if year < 100:
        year += 2000 if year < 70 else 1900
    # Days-from-civil (Howard Hinnant's algorithm), UTC epoch.
    y = year - (1 if month <= 2 else 0)
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    mp = (month + 9) % 12
    doy = (153 * mp + 2) // 5 + day - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    days = era * 146097 + doe - 719468
    return float(days * 86400 + hour * 3600 + minute * 60 +
                 second)
'''

_HTTP_CLIENT = r'''
# http.client subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# Real HTTP/1.1 client over the socket shim: request/response,
# Content-Length and chunked bodies, headers, keep-alive
# basics.  HTTPSConnection raises NotImplementedError (no TLS
# in the standalone runtime; use --ffi for real ssl).
import socket
from typing import Any

HTTP_PORT = 80
HTTPS_PORT = 443

responses = {
    100: "Continue", 101: "Switching Protocols",
    200: "OK", 201: "Created", 202: "Accepted",
    203: "Non-Authoritative Information", 204: "No Content",
    205: "Reset Content", 206: "Partial Content",
    300: "Multiple Choices", 301: "Moved Permanently",
    302: "Found", 303: "See Other", 304: "Not Modified",
    307: "Temporary Redirect", 308: "Permanent Redirect",
    400: "Bad Request", 401: "Unauthorized", 403: "Forbidden",
    404: "Not Found", 405: "Method Not Allowed",
    406: "Not Acceptable", 408: "Request Timeout",
    409: "Conflict", 410: "Gone", 411: "Length Required",
    413: "Request Entity Too Large",
    414: "Request-URI Too Long",
    415: "Unsupported Media Type",
    416: "Requested Range Not Satisfiable",
    417: "Expectation Failed", 418: "I'm a Teapot",
    422: "Unprocessable Entity", 429: "Too Many Requests",
    500: "Internal Server Error", 501: "Not Implemented",
    502: "Bad Gateway", 503: "Service Unavailable",
    504: "Gateway Timeout", 505: "HTTP Version Not Supported",
}


class HTTPException(Exception):
    pass


class NotConnected(HTTPException):
    pass


class InvalidURL(HTTPException):
    pass


class UnknownProtocol(HTTPException):
    pass


class UnknownTransferEncoding(HTTPException):
    pass


class UnimplementedFileMode(HTTPException):
    pass


class IncompleteRead(HTTPException):
    def __init__(self, partial: Any, expected: Any = None):
        self.partial = partial
        self.expected = expected
        super().__init__(str(expected))

    def __str__(self) -> str:
        return ("IncompleteRead(" + repr(len(self.partial)) +
                " bytes read, " + repr(self.expected) +
                " more expected)")


class ImproperConnectionState(HTTPException):
    pass


class CannotSendRequest(ImproperConnectionState):
    pass


class CannotSendHeader(ImproperConnectionState):
    pass


class ResponseNotReady(ImproperConnectionState):
    pass


class BadStatusLine(HTTPException):
    def __init__(self, line: Any):
        self.line = line
        super().__init__(str(line))

    def __str__(self) -> str:
        return repr(self.line)


class RemoteDisconnected(ConnectionResetError, BadStatusLine):
    pass


class _Headers:
    """Case-insensitive multi-value header container."""

    def __init__(self, pairs: Any = None):
        self._pairs: list[Any] = list(pairs) if pairs else []

    def add(self, name: str, value: str) -> None:
        self._pairs.append((name, value))

    def get(self, name: str, default: Any = None) -> Any:
        values = self.get_all(name)
        if not values:
            return default
        return ", ".join(values)

    def get_all(self, name: str, default: Any = None) -> Any:
        lower = name.lower()
        values: list[Any] = []
        for pair in self._pairs:
            if str(pair[0]).lower() == lower:
                values.append(pair[1])
        return values if values else default

    def __getitem__(self, name: str) -> Any:
        value = self.get(name)
        if value is None:
            raise KeyError(name)
        return value

    def __contains__(self, name: str) -> bool:
        return self.get(name) is not None

    def keys(self) -> Any:
        return [pair[0] for pair in self._pairs]

    def values(self) -> Any:
        return [pair[1] for pair in self._pairs]

    def items(self) -> Any:
        return list(self._pairs)

    def __iter__(self) -> Any:
        for key in self.keys():
            yield key

    def __len__(self) -> int:
        return len(self._pairs)

    def __repr__(self) -> str:
        return repr(self._pairs)


def parse_headers(fp: Any, _class: Any = None) -> Any:
    pairs: Any = []
    while True:
        line = fp.readline()
        if isinstance(line, str):
            line = line.encode()
        if line in (b"\r\n", b"\n", b""):
            break
        text = line.decode("iso-8859-1").rstrip("\r\n")
        if text[:1] in (" ", "\t") and pairs:
            name, value = pairs[-1]
            pairs[-1] = (name, value + " " + text.strip())
            continue
        if ":" not in text:
            continue
        name, _, value = text.partition(":")
        pairs.append((name.strip(), value.strip()))
    return _Headers(pairs)


class HTTPMessage(_Headers):
    pass


class HTTPResponse:
    def __init__(self, sock: Any, debuglevel: int = 0,
                 method: Any = None, url: Any = None):
        self._sock: Any = sock
        self.debuglevel = debuglevel
        self._method = method
        self.url = url
        self.version = 11
        self.status = 0
        self.reason = ""
        self.headers: Any = _Headers()
        self.msg: Any = self.headers
        self._fp: Any = None
        self._length: Any = None
        self._chunked = False
        self._chunk_left = 0
        self._body: Any = b""
        self._body_read = False
        self.will_close = True
        self.closed = False

    def _readline(self) -> bytes:
        return self._fp.readline()

    def begin(self) -> None:
        if self._fp is None:
            if hasattr(self._sock, "makefile"):
                self._fp = self._sock.makefile("rb")
            else:
                self._fp = self._sock
        line = self._readline()
        if not line:
            raise RemoteDisconnected(
                "Remote end closed connection without response")
        text = line.decode("iso-8859-1").strip()
        parts = text.split(None, 2)
        if len(parts) < 2 or not parts[0].startswith("HTTP/"):
            raise BadStatusLine(text)
        version = parts[0][5:]
        if version == "1.1":
            self.version = 11
        elif version == "1.0":
            self.version = 10
        else:
            self.version = 11
        self.status = int(parts[1])
        self.reason = parts[2] if len(parts) > 2 else ""
        self.headers = parse_headers(self._fp)
        self.msg = self.headers
        transfer_value = self.headers.get("transfer-encoding")
        transfer = ""
        if transfer_value is not None:
            transfer = str(transfer_value)
        self._chunked = "chunked" in transfer.lower()
        length = self.headers.get("content-length")
        self._length = int(length) if length is not None else None
        connection_value = self.headers.get("connection")
        connection = ""
        if connection_value is not None:
            connection = str(connection_value).lower()
        if self.version == 11:
            self.will_close = "close" in connection
        else:
            self.will_close = "keep-alive" not in connection
        if self._method == "HEAD" or self.status in (204, 304) or \
                100 <= self.status < 200:
            self._length = 0
            self._chunked = False

    def getheader(self, name: str, default: Any = None) -> Any:
        return self.headers.get(name, default)

    def getheaders(self) -> Any:
        return self.headers.items()

    def info(self) -> Any:
        return self.headers

    def _read_chunked(self, amount: int) -> bytes:
        chunks: Any = []
        remaining = amount
        while remaining > 0:
            if self._chunk_left == 0:
                line = self._readline().strip()
                if not line:
                    break
                size_text = line.split(b";")[0]
                size = int(size_text, 16)
                if size == 0:
                    # Trailers until blank line.
                    while True:
                        trailer = self._readline()
                        if trailer in (b"\r\n", b"\n", b""):
                            break
                    self._chunked = False
                    self._length = 0
                    break
                self._chunk_left = size
            take = min(remaining, self._chunk_left)
            data = self._fp.read(take)
            if not data:
                break
            chunks.append(data)
            self._chunk_left -= len(data)
            remaining -= len(data)
            if self._chunk_left == 0:
                self._readline()
        return b"".join(chunks)

    def read(self, amt: Any = None) -> bytes:
        if self._body_read and amt is None:
            return self._body
        if amt is not None and amt < 0:
            amt = None
        if self._chunked:
            data = self._read_chunked(
                amt if amt is not None else 1 << 62)
        elif self._length is not None:
            want = self._length if amt is None else min(
                amt, self._length)
            data = self._fp.read(want) if want > 0 else b""
            self._length -= len(data)
        else:
            data = self._fp.read(
                amt if amt is not None else -1)
        if amt is None:
            self._body = data
            self._body_read = True
            if self.will_close:
                self.close()
        return data

    def readline(self, limit: int = -1) -> bytes:
        if self._chunked or self._length is not None:
            data = self.read()
            if limit >= 0:
                return data[:limit]
            return data
        return self._fp.readline(limit)

    def readlines(self, hint: int = -1) -> Any:
        data = self.read()
        return data.splitlines(True)

    def close(self) -> None:
        if not self.closed:
            self.closed = True
            try:
                if self._fp is not None:
                    self._fp.close()
            except Exception:
                pass
            try:
                if hasattr(self._sock, "close"):
                    self._sock.close()
            except Exception:
                pass

    def isclosed(self) -> bool:
        return self.closed

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> bytes:
        line = self.readline()
        if not line:
            raise StopIteration
        return line

    def __repr__(self) -> str:
        return ("<http.client.HTTPResponse object at " +
                str(id(self)) + ">")


class HTTPConnection:
    default_port = HTTP_PORT
    response_class = HTTPResponse

    def __init__(self, host: str, port: Any = None,
                 strict: Any = None, timeout: Any = None,
                 source_address: Any = None,
                 blocksize: int = 8192):
        self.host = host
        self.port = int(port) if port is not None \
            else self.default_port
        self.timeout = timeout
        self.source_address = source_address
        self.blocksize = blocksize
        self.sock: Any = None
        self.debuglevel = 0
        self._buffer: list[bytes] = []
        self._response: Any = None
        self._method: Any = None
        self._url: Any = None

    def set_debuglevel(self, level: int) -> None:
        self.debuglevel = level

    def connect(self) -> None:
        if self.sock is not None:
            return
        family = socket.AF_INET6 if ":" in self.host \
            else socket.AF_INET
        sock: Any = socket.socket(family, socket.SOCK_STREAM)
        if self.timeout is not None:
            sock.settimeout(self.timeout)
        if self.source_address is not None:
            sock.bind(self.source_address)
        sock.connect((self.host, self.port))
        self.sock = sock

    def close(self) -> None:
        if self.sock is not None:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None

    def _send(self, data: Any) -> None:
        if self.sock is None:
            self.connect()
        if isinstance(data, str):
            data = data.encode("iso-8859-1")
        data = bytes(data)
        if hasattr(self.sock, "sendall"):
            self.sock.sendall(data)
        else:
            self.sock.send(data)

    def putrequest(self, method: str, url: str,
                   skip_host: bool = False,
                   skip_accept_encoding: bool = False) -> None:
        self._method = method
        self._url = url
        self._buffer = [(method + " " + url +
                         " HTTP/1.1\r\n").encode("iso-8859-1")]
        if not skip_host:
            host_header = self.host
            if self.port != self.default_port:
                host_header += ":" + str(self.port)
            self.putheader("Host", host_header)
        if not skip_accept_encoding:
            self.putheader("Accept-Encoding", "identity")

    def putheader(self, header: str, *values: Any) -> None:
        for value in values:
            line = header + ": " + str(value) + "\r\n"
            self._buffer.append(line.encode("iso-8859-1"))

    def endheaders(self, message_body: Any = None) -> None:
        self._buffer.append(b"\r\n")
        data = b"".join(self._buffer)
        self._buffer = []
        self._send(data)
        if message_body is not None:
            self.send(message_body)

    def send(self, data: Any) -> None:
        if isinstance(data, str):
            data = data.encode("iso-8859-1")
        self._send(bytes(data))

    def request(self, method: str, url: str, body: Any = None,
                headers: Any = None, *,
                encode_chunked: bool = False) -> None:
        header_map: Any = {}
        if headers:
            for key in headers:
                header_map[key.lower()] = headers[key]
        self.putrequest(
            method, url,
            skip_host="host" in header_map,
            skip_accept_encoding="accept-encoding" in header_map)
        if body is not None and \
                "content-length" not in header_map and \
                not encode_chunked:
            length = len(body)
            self.putheader("Content-Length", str(length))
        if headers:
            for key in headers:
                self.putheader(key, headers[key])
        if encode_chunked:
            self.putheader("Transfer-Encoding", "chunked")
            self.endheaders()
            if body is not None:
                raw = body.encode() if isinstance(body, str) \
                    else bytes(body)
                if raw:
                    self._send(format(len(raw), "x").encode() +
                               b"\r\n" + raw + b"\r\n")
                self._send(b"0\r\n\r\n")
        else:
            self.endheaders(body)

    def getresponse(self) -> Any:
        if self.sock is None:
            raise ResponseNotReady()
        response: Any = HTTPResponse(
            self.sock, debuglevel=self.debuglevel,
            method=self._method, url=self._url)
        response.begin()
        self._response = response
        if response.will_close:
            self.sock = None
        return response

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.close()
        return False


class HTTPSConnection(HTTPConnection):
    default_port = HTTPS_PORT

    def __init__(self, host: str, port: Any = None,
                 key_file: Any = None, cert_file: Any = None,
                 timeout: Any = None, source_address: Any = None,
                 context: Any = None, check_hostname: Any = None,
                 blocksize: int = 8192):
        HTTPConnection.__init__(
            self, host, port, timeout=timeout,
            source_address=source_address, blocksize=blocksize)

    def connect(self) -> None:
        raise NotImplementedError(
            "pyaot http.client: HTTPS/TLS is not supported in "
            "the standalone runtime (use --ffi for real ssl)")
'''

_HTTP_SERVER = r'''
# http.server subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# Real HTTP server over the socket shim: HTTPServer with
# serve_forever/handle_request/shutdown, BaseHTTPRequestHandler
# subclassing with do_GET/do_POST/..., send_response/
# send_header/end_headers/send_error, rfile/wfile, HTTP/1.0
# and HTTP/1.1 close semantics.  ThreadingHTTPServer is
# sequential (the standalone runtime is single-threaded;
# documented -- requests are handled one at a time, which is
# correct but not concurrent).  SimpleHTTPRequestHandler
# serves files from a directory.
import os
import socket
import time
from typing import Any
from urllib.parse import unquote, urlparse

import _pyaot_io
from http.client import _Headers


def _date_time_string(timestamp: Any = None) -> str:
    if timestamp is None:
        timestamp = time.time()
    return time.strftime(
        "%a, %d %b %Y %H:%M:%S GMT", time.gmtime(timestamp))


class HTTPServer:
    allow_reuse_address = 1
    daemon_threads = False
    request_queue_size = 5
    address_family = socket.AF_INET

    def __init__(self, server_address: Any,
                 RequestHandlerClass: Any,
                 bind_and_activate: bool = True):
        self.server_address: Any = server_address
        self.RequestHandlerClass: Any = RequestHandlerClass
        self.timeout: Any = None
        self._shutdown = False
        self._is_shut_down = False
        host = server_address[0]
        family = socket.AF_INET6 if ":" in str(host) \
            else socket.AF_INET
        self.address_family = family
        self.socket: Any = socket.socket(
            family, socket.SOCK_STREAM)
        if self.allow_reuse_address:
            self.socket.setsockopt(
                socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if bind_and_activate:
            self.server_bind()
            self.server_activate()

    def server_bind(self) -> None:
        self.socket.bind(self.server_address)
        self.server_address = self.socket.getsockname()
        self.server_name = self.server_address[0]
        self.server_port = self.server_address[1]

    def server_activate(self) -> None:
        self.socket.listen(self.request_queue_size)

    def get_request(self) -> Any:
        return self.socket.accept()

    def handle_error(self, request: Any,
                     client_address: Any) -> None:
        raise

    def process_request(self, request: Any,
                        client_address: Any) -> None:
        self.finish_request(request, client_address)
        self.shutdown_request(request)

    def finish_request(self, request: Any,
                       client_address: Any) -> None:
        self.RequestHandlerClass(request, client_address, self)

    def shutdown_request(self, request: Any) -> None:
        try:
            request.shutdown(socket.SHUT_WR)
        except OSError:
            pass
        self.close_request(request)

    def close_request(self, request: Any) -> None:
        try:
            request.close()
        except OSError:
            pass

    def handle_request(self) -> None:
        timeout = self.timeout
        if timeout is not None:
            ready, _w = _pyaot_io.poll(
                [self.socket.fileno()], [],
                int(float(timeout) * 1000))
            if not ready:
                self.handle_timeout()
                return
        try:
            request, client_address = self.get_request()
        except OSError:
            return
        try:
            self.process_request(request, client_address)
        except Exception:
            self.handle_error(request, client_address)
            self.shutdown_request(request)

    def handle_timeout(self) -> None:
        pass

    def serve_forever(self, poll_interval: float = 0.5) -> None:
        self._shutdown = False
        self._is_shut_down = False
        try:
            while not self._shutdown:
                ready, _w = _pyaot_io.poll(
                    [self.socket.fileno()], [],
                    int(poll_interval * 1000))
                if ready:
                    self.handle_request()
        finally:
            self._is_shut_down = True

    def shutdown(self) -> None:
        self._shutdown = True

    def server_close(self) -> None:
        self.socket.close()

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self.server_close()
        return False


class ThreadingHTTPServer(HTTPServer):
    # Sequential in the standalone runtime (single-threaded);
    # see module header.
    daemon_threads = True


class BaseHTTPRequestHandler:
    server_version = "BaseHTTP/0.6"
    sys_version = "pyaot"
    protocol_version = "HTTP/1.0"
    default_request_version = "HTTP/0.9"
    responses = {
        100: ("Continue", "Request received, please continue"),
        101: ("Switching Protocols", "Switching to new protocol"),
        200: ("OK", "Request fulfilled, document follows"),
        201: ("Created", "Document created, URL follows"),
        202: ("Accepted", "Request accepted, processing continues"),
        204: ("No Content", "Request fulfilled, nothing follows"),
        206: ("Partial Content", "Partial content follows"),
        301: ("Moved Permanently", "Object moved permanently"),
        302: ("Found", "Object moved temporarily"),
        303: ("See Other", "Object moved -- see Method and URL list"),
        304: ("Not Modified", "Document has not changed"),
        307: ("Temporary Redirect", "Object moved temporarily"),
        308: ("Permanent Redirect", "Object moved permanently"),
        400: ("Bad Request", "Bad request syntax or unsupported method"),
        401: ("Unauthorized", "No permission -- see authorization schemes"),
        403: ("Forbidden", "Request forbidden -- authorization will not help"),
        404: ("Not Found", "Nothing matches the given URI"),
        405: ("Method Not Allowed", "Specified method is invalid for this resource"),
        408: ("Request Timeout", "Request timed out; try again later"),
        411: ("Length Required", "Client must specify Content-Length"),
        413: ("Request Entity Too Large", "Entity is too large"),
        414: ("Request-URI Too Long", "URI is too long"),
        415: ("Unsupported Media Type", "Entity body in unsupported format"),
        417: ("Expectation Failed", "Expectation could not be satisfied"),
        500: ("Internal Server Error", "Server got itself in trouble"),
        501: ("Not Implemented", "Server does not support this operation"),
        502: ("Bad Gateway", "Invalid responses from another server"),
        503: ("Service Unavailable", "The server cannot process the request"),
        504: ("Gateway Timeout", "The gateway server did not receive a timely response"),
        505: ("HTTP Version Not Supported", "Cannot fulfill request"),
    }

    def __init__(self, request: Any, client_address: Any,
                 server: Any):
        self.request: Any = request
        self.client_address: Any = client_address
        self.server: Any = server
        self.rfile: Any = request.makefile("rb")
        self.wfile: Any = request.makefile("wb")
        self.command = ""
        self.path = ""
        self.request_version = self.default_request_version
        self.headers: Any = None
        self.close_connection = True
        self._headers_buffer: list[bytes] = []
        self.handle()

    def handle(self) -> None:
        self.close_connection = True
        self.handle_one_request()
        while not self.close_connection:
            self.handle_one_request()

    def handle_one_request(self) -> None:
        self.raw_requestline = self.rfile.readline(65537)
        if len(self.raw_requestline) > 65536:
            self.requestline = ""
            self.request_version = ""
            self.command = ""
            self.send_error(414)
            return
        if not self.raw_requestline:
            self.close_connection = True
            return
        if not self.parse_request():
            return
        method_name = "do_" + self.command
        method = getattr(self, method_name, None)
        if method is None:
            self.send_error(
                501, "Unsupported method (" + repr(self.command) +
                ")")
            return
        method()
        try:
            self.wfile.flush()
        except OSError:
            self.close_connection = True

    def parse_request(self) -> bool:
        self.command = ""
        self.request_version = self.default_request_version
        self.close_connection = True
        requestline = self.raw_requestline.decode(
            "iso-8859-1").rstrip("\r\n")
        self.requestline = requestline
        words = requestline.split()
        if len(words) == 0:
            return False
        if len(words) >= 3:
            version = words[-1]
            if not version.startswith("HTTP/"):
                self.send_error(400, "Bad request version (" +
                                repr(version) + ")")
                return False
            self.request_version = version
            self.command = words[0]
            self.path = " ".join(words[1:-1])
        elif len(words) == 2:
            self.command = words[0]
            self.path = words[1]
            self.close_connection = True
            if self.command != "GET":
                self.send_error(400, "Bad HTTP/0.9 request type (" +
                                repr(self.command) + ")")
                return False
        else:
            self.send_error(400, "Bad request syntax (" +
                            repr(requestline) + ")")
            return False
        # Headers.
        pairs: Any = []
        while True:
            line = self.rfile.readline()
            if line in (b"\r\n", b"\n", b""):
                break
            text = line.decode("iso-8859-1").rstrip("\r\n")
            if text[:1] in (" ", "\t") and pairs:
                name, value = pairs[-1]
                pairs[-1] = (name, value + " " + text.strip())
                continue
            if ":" in text:
                name, _, value = text.partition(":")
                pairs.append((name.strip(), value.strip()))
        self.headers = _Headers(pairs)
        connection_value = self.headers.get("connection")
        connection = ""
        if connection_value is not None:
            connection = str(connection_value).lower()
        if self.request_version >= "HTTP/1.1" and \
                self.protocol_version >= "HTTP/1.1":
            self.close_connection = "close" in connection
        elif "keep-alive" in connection and \
                self.protocol_version >= "HTTP/1.1":
            self.close_connection = False
        else:
            self.close_connection = True
        return True

    def version_string(self) -> str:
        return self.server_version + " " + self.sys_version

    def date_time_string(self, timestamp: Any = None) -> str:
        return _date_time_string(timestamp)

    def address_string(self) -> str:
        return str(self.client_address[0])

    def log_request(self, code: Any = "-", size: Any = "-") -> None:
        self.log_message('"%s" %s %s', self.requestline,
                         str(code), str(size))

    def log_error(self, format: str, *args: Any) -> None:
        self.log_message(format, *args)

    def log_message(self, format: str, *args: Any) -> None:
        message = format % args if args else format
        import sys as _sys
        _sys.stderr.write(
            self.address_string() + " - - [" +
            self.log_date_time_string() + "] " + message + "\n")

    def log_date_time_string(self) -> str:
        return time.strftime("%d/%b/%Y:%H:%M:%S %z",
                             time.localtime())

    def send_response_only(self, code: int,
                           message: Any = None) -> None:
        if message is None:
            if code in self.responses:
                message = self.responses[code][0]
            else:
                message = "???"
        line = (self.protocol_version + " " + str(code) + " " +
                message + "\r\n")
        self._headers_buffer.append(line.encode("iso-8859-1"))
        self.log_request(code)

    def send_response(self, code: int,
                      message: Any = None) -> None:
        self.log_request(code)
        self.send_response_only(code, message)
        self.send_header("Server", self.version_string())
        self.send_header("Date", self.date_time_string())

    def send_header(self, keyword: str, value: Any) -> None:
        line = keyword + ": " + str(value) + "\r\n"
        self._headers_buffer.append(line.encode("iso-8859-1"))

    def end_headers(self) -> None:
        self._headers_buffer.append(b"\r\n")
        data = b"".join(self._headers_buffer)
        self._headers_buffer = []
        self.wfile.write(data)

    def send_error(self, code: int, message: Any = None,
                   explain: Any = None) -> None:
        if message is None:
            if code in self.responses:
                message = self.responses[code][0]
            else:
                message = "???"
        if explain is None:
            if code in self.responses:
                explain = self.responses[code][1]
            else:
                explain = "Sorry, nothing matches the given URI."
        body = ("<!DOCTYPE HTML>\n<html lang=\"en\">\n"
                "<head><meta charset=\"utf-8\">\n<title>Error "
                "response</title>\n</head>\n<body>\n<h1>Error "
                "response</h1>\n<p>Error code: " + str(code) +
                "</p>\n<p>Message: " + message +
                ".</p>\n<p>Error code explanation: " + str(code) +
                " - " + explain + ".</p>\n</body>\n</html>\n")
        raw = body.encode("utf-8")
        self.send_response(code, message)
        self.send_header("Connection", "close")
        self.send_header("Content-Type", "text/html;charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(raw)
        self.close_connection = True


class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    server_version = "SimpleHTTP/0.6"

    def __init__(self, request: Any, client_address: Any,
                 server: Any, directory: Any = None):
        self.directory = directory if directory is not None \
            else os.getcwd()
        BaseHTTPRequestHandler.__init__(
            self, request, client_address, server)

    def do_GET(self) -> None:
        self._serve(head=False)

    def do_HEAD(self) -> None:
        self._serve(head=True)

    def _serve(self, head: bool) -> None:
        parsed: Any = urlparse(self.path)
        relative = unquote(parsed.path).lstrip("/")
        full = os.path.normpath(
            os.path.join(self.directory, relative))
        root = os.path.normpath(self.directory)
        if not (full == root or full.startswith(root + "/")):
            self.send_error(403, "Forbidden")
            return
        if os.path.isdir(full):
            for index in ("index.html", "index.htm"):
                candidate = os.path.join(full, index)
                if os.path.isfile(candidate):
                    full = candidate
                    break
            else:
                self.send_error(403, "Directory listing forbidden")
                return
        if not os.path.isfile(full):
            self.send_error(404, "File not found")
            return
        size = os.path.getsize(full)
        self.send_response(200)
        self.send_header("Content-Type",
                         self.guess_type(full))
        self.send_header("Content-Length", str(size))
        self.end_headers()
        if not head:
            with open(full, "rb") as source:
                while True:
                    chunk = source.read(65536)
                    if not chunk:
                        break
                    self.wfile.write(chunk)

    def guess_type(self, path: str) -> str:
        import mimetypes
        guessed, _encoding = mimetypes.guess_type(path)
        return guessed if guessed else "application/octet-stream"


def test(HandlerClass: Any = BaseHTTPRequestHandler,
         ServerClass: Any = HTTPServer,
         protocol: str = "HTTP/1.0", port: int = 8000,
         bind: Any = None) -> None:
    server_address = (bind if bind else "", port)
    HandlerClass.protocol_version = protocol
    httpd: Any = ServerClass(server_address, HandlerClass)
    host, actual_port = httpd.socket.getsockname()[:2]
    print("Serving HTTP on", host, "port", actual_port, "...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
'''

_OPERATOR = r'''
# operator subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  The full CPython
# operator function set is provided; each function applies the
# corresponding operator to its arguments, so semantics (including
# exceptions) match the equivalent expression.
from typing import Any

__all__ = [
    "abs", "add", "and_", "attrgetter", "call", "concat",
    "contains", "countOf", "delitem", "eq", "floordiv", "ge",
    "getitem", "gt", "iadd", "iand", "iconcat", "ifloordiv",
    "ilshift", "imatmul", "imod", "imul", "index", "indexOf",
    "inv", "invert", "ior", "ipow", "irshift", "is_", "is_not",
    "isub", "itemgetter", "itruediv", "ixor", "le", "length_hint",
    "lshift", "lt", "matmul", "methodcaller", "mod", "mul", "ne",
    "neg", "not_", "or_", "pos", "pow", "rshift", "setitem",
    "sub", "truediv", "truth", "xor",
]


def abs(a: Any) -> Any:
    method: Any = getattr(a, "__abs__", None)
    if method is not None:
        return method()
    if a < 0:
        return -a
    return a


def add(a: Any, b: Any) -> Any:
    return a + b


def and_(a: Any, b: Any) -> Any:
    return a & b


def call(obj: Any, *args: list[Any],
         **kwargs: dict[str, Any]) -> Any:
    return obj(*args, **kwargs)


def concat(a: Any, b: Any) -> Any:
    return a + b


def contains(a: Any, b: Any) -> bool:
    return b in a


def countOf(a: Any, b: Any) -> int:
    count = 0
    for item in a:
        if item is b or item == b:
            count += 1
    return count


def delitem(a: Any, b: Any) -> None:
    del a[b]
    return None


def eq(a: Any, b: Any) -> Any:
    return a == b


def floordiv(a: Any, b: Any) -> Any:
    return a // b


def ge(a: Any, b: Any) -> Any:
    return a >= b


def getitem(a: Any, b: Any) -> Any:
    return a[b]


def gt(a: Any, b: Any) -> Any:
    return a > b


def iadd(a: Any, b: Any) -> Any:
    a += b
    return a


def iand(a: Any, b: Any) -> Any:
    a &= b
    return a


def iconcat(a: Any, b: Any) -> Any:
    a += b
    return a


def ifloordiv(a: Any, b: Any) -> Any:
    a //= b
    return a


def ilshift(a: Any, b: Any) -> Any:
    a <<= b
    return a


def imatmul(a: Any, b: Any) -> Any:
    a @= b
    return a


def imod(a: Any, b: Any) -> Any:
    a %= b
    return a


def imul(a: Any, b: Any) -> Any:
    a *= b
    return a


def index(a: Any) -> int:
    if isinstance(a, bool):
        return int(a)
    if isinstance(a, int):
        return a
    method: Any = getattr(a, "__index__", None)
    if method is not None:
        result: Any = method()
        if isinstance(result, bool):
            return int(result)
        if isinstance(result, int):
            return result
        raise TypeError("__index__ returned non-int "
                        "(type " + type(result).__name__ + ")")
    raise TypeError("'" + type(a).__name__ +
                    "' object cannot be interpreted as an integer")


def indexOf(a: Any, b: Any) -> int:
    index = 0
    for item in a:
        if item is b or item == b:
            return index
        index += 1
    raise ValueError("sequence.index(x): x not in sequence")


def inv(a: Any) -> Any:
    return ~a


def invert(a: Any) -> Any:
    return ~a


def ior(a: Any, b: Any) -> Any:
    a |= b
    return a


def ipow(a: Any, b: Any) -> Any:
    a **= b
    return a


def irshift(a: Any, b: Any) -> Any:
    a >>= b
    return a


def is_(a: Any, b: Any) -> bool:
    return a is b


def is_not(a: Any, b: Any) -> bool:
    return a is not b


def isub(a: Any, b: Any) -> Any:
    a -= b
    return a


def itruediv(a: Any, b: Any) -> Any:
    a /= b
    return a


def ixor(a: Any, b: Any) -> Any:
    a ^= b
    return a


def le(a: Any, b: Any) -> Any:
    return a <= b


def length_hint(obj: Any, default: int = 0) -> int:
    try:
        return len(obj)
    except TypeError:
        pass
    method: Any = getattr(obj, "__length_hint__", None)
    if method is not None:
        result: Any = method()
        if isinstance(result, int) and result >= 0:
            return result
        raise TypeError("__length_hint__() should return >= 0")
    return default


def lshift(a: Any, b: Any) -> Any:
    return a << b


def lt(a: Any, b: Any) -> Any:
    return a < b


def matmul(a: Any, b: Any) -> Any:
    return a @ b


def mod(a: Any, b: Any) -> Any:
    return a % b


def mul(a: Any, b: Any) -> Any:
    return a * b


def ne(a: Any, b: Any) -> Any:
    return a != b


def neg(a: Any) -> Any:
    return -a


def not_(a: Any) -> bool:
    return not a


def or_(a: Any, b: Any) -> Any:
    return a | b


def pos(a: Any) -> Any:
    return +a


def pow(a: Any, b: Any) -> Any:
    return a ** b


def rshift(a: Any, b: Any) -> Any:
    return a >> b


def setitem(a: Any, b: Any, c: Any) -> None:
    a[b] = c
    return None


def sub(a: Any, b: Any) -> Any:
    return a - b


def truediv(a: Any, b: Any) -> Any:
    return a / b


def truth(a: Any) -> bool:
    return bool(a)


def xor(a: Any, b: Any) -> Any:
    return a ^ b


class itemgetter:
    def __init__(self, *items: list[Any]):
        if len(items) == 0:
            raise TypeError("itemgetter expected 1 argument, "
                            "got 0")
        stored: Any = []
        for item in items:
            stored.append(item)
        self.items: Any = tuple(stored)

    def __call__(self, obj: Any) -> Any:
        if len(self.items) == 1:
            return obj[self.items[0]]
        result: Any = []
        for item in self.items:
            result.append(obj[item])
        return tuple(result)

    def __repr__(self) -> str:
        parts: Any = []
        for item in self.items:
            parts.append(repr(item))
        return "operator.itemgetter(" + ", ".join(parts) + ")"


class attrgetter:
    def __init__(self, *attrs: list[Any]):
        if len(attrs) == 0:
            raise TypeError("attrgetter expected 1 argument, "
                            "got 0")
        for attr in attrs:
            if not isinstance(attr, str):
                raise TypeError("attribute name must be a string")
        stored: Any = []
        for attr in attrs:
            stored.append(attr)
        self.attrs: Any = tuple(stored)

    def _get_one(self, obj: Any, attr: str) -> Any:
        result: Any = obj
        for part in attr.split("."):
            result = getattr(result, part)
        return result

    def __call__(self, obj: Any) -> Any:
        if len(self.attrs) == 1:
            return self._get_one(obj, self.attrs[0])
        result: Any = []
        for attr in self.attrs:
            result.append(self._get_one(obj, attr))
        return tuple(result)

    def __repr__(self) -> str:
        parts: Any = []
        for attr in self.attrs:
            parts.append(repr(attr))
        return "operator.attrgetter(" + ", ".join(parts) + ")"


class methodcaller:
    def __init__(self, name: Any, *args: list[Any],
                 **kwargs: dict[str, Any]):
        if not isinstance(name, str):
            raise TypeError("method name must be a string")
        self.name: Any = name
        stored: Any = []
        for arg in args:
            stored.append(arg)
        self.args: Any = tuple(stored)
        kw: Any = {}
        for key in kwargs:
            kw[key] = kwargs[key]
        self.kwargs: Any = kw

    def __call__(self, obj: Any) -> Any:
        method: Any = getattr(obj, self.name)
        return method(*self.args, **self.kwargs)

    def __repr__(self) -> str:
        parts: Any = [repr(self.name)]
        for arg in self.args:
            parts.append(repr(arg))
        for key in self.kwargs:
            parts.append(key + "=" + repr(self.kwargs[key]))
        return "operator.methodcaller(" + ", ".join(parts) + ")"



def __abs__(a: Any) -> Any:
    return abs(a)

def __add__(a: Any, b: Any) -> Any:
    return add(a, b)

def __and__(a: Any, b: Any) -> Any:
    return and_(a, b)

def __call__(obj: Any, *args: list[Any],
             **kwargs: dict[str, Any]) -> Any:
    return call(obj, *args, **kwargs)

def __concat__(a: Any, b: Any) -> Any:
    return concat(a, b)

def __contains__(a: Any, b: Any) -> Any:
    return contains(a, b)

def __delitem__(a: Any, b: Any) -> Any:
    return delitem(a, b)

def __eq__(a: Any, b: Any) -> Any:
    return eq(a, b)

def __floordiv__(a: Any, b: Any) -> Any:
    return floordiv(a, b)

def __ge__(a: Any, b: Any) -> Any:
    return ge(a, b)

def __getitem__(a: Any, b: Any) -> Any:
    return getitem(a, b)

def __gt__(a: Any, b: Any) -> Any:
    return gt(a, b)

def __iadd__(a: Any, b: Any) -> Any:
    return iadd(a, b)

def __iand__(a: Any, b: Any) -> Any:
    return iand(a, b)

def __iconcat__(a: Any, b: Any) -> Any:
    return iconcat(a, b)

def __ifloordiv__(a: Any, b: Any) -> Any:
    return ifloordiv(a, b)

def __ilshift__(a: Any, b: Any) -> Any:
    return ilshift(a, b)

def __imatmul__(a: Any, b: Any) -> Any:
    return imatmul(a, b)

def __imod__(a: Any, b: Any) -> Any:
    return imod(a, b)

def __imul__(a: Any, b: Any) -> Any:
    return imul(a, b)

def __index__(a: Any) -> Any:
    return index(a)

def __inv__(a: Any) -> Any:
    return inv(a)

def __invert__(a: Any) -> Any:
    return invert(a)

def __ior__(a: Any, b: Any) -> Any:
    return ior(a, b)

def __ipow__(a: Any, b: Any) -> Any:
    return ipow(a, b)

def __irshift__(a: Any, b: Any) -> Any:
    return irshift(a, b)

def __is__(a: Any, b: Any) -> Any:
    return is_(a, b)

def __is_not__(a: Any, b: Any) -> Any:
    return is_not(a, b)

def __isub__(a: Any, b: Any) -> Any:
    return isub(a, b)

def __itruediv__(a: Any, b: Any) -> Any:
    return itruediv(a, b)

def __ixor__(a: Any, b: Any) -> Any:
    return ixor(a, b)

def __le__(a: Any, b: Any) -> Any:
    return le(a, b)

def __lshift__(a: Any, b: Any) -> Any:
    return lshift(a, b)

def __lt__(a: Any, b: Any) -> Any:
    return lt(a, b)

def __matmul__(a: Any, b: Any) -> Any:
    return matmul(a, b)

def __mod__(a: Any, b: Any) -> Any:
    return mod(a, b)

def __mul__(a: Any, b: Any) -> Any:
    return mul(a, b)

def __ne__(a: Any, b: Any) -> Any:
    return ne(a, b)

def __neg__(a: Any) -> Any:
    return neg(a)

def __not__(a: Any) -> Any:
    return not_(a)

def __or__(a: Any, b: Any) -> Any:
    return or_(a, b)

def __pos__(a: Any) -> Any:
    return pos(a)

def __pow__(a: Any, b: Any) -> Any:
    return pow(a, b)

def __rshift__(a: Any, b: Any) -> Any:
    return rshift(a, b)

def __setitem__(a: Any, b: Any, c: Any) -> Any:
    return setitem(a, b, c)

def __sub__(a: Any, b: Any) -> Any:
    return sub(a, b)

def __truediv__(a: Any, b: Any) -> Any:
    return truediv(a, b)

def __truth__(a: Any) -> Any:
    return truth(a)

def __xor__(a: Any, b: Any) -> Any:
    return xor(a, b)
'''

_IPADDRESS = r'''
# ipaddress subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# IPv4/IPv6 addresses, networks and interfaces: parsing (strict
# dotted-decimal IPv4, RFC 4291 IPv6 with :: compression,
# embedded IPv4 tail and %scope_id), containment, hosts(),
# subnets()/supernet(), overlaps/subnet_of/supernet_of,
# address_exclude(), collapse_addresses() and
# summarize_address_range().  is_private/is_global follow the
# IANA special-purpose registries as in CPython 3.12.
from typing import Any

__all__ = [
    "ip_address", "ip_network", "ip_interface",
    "IPv4Address", "IPv4Network", "IPv4Interface",
    "IPv6Address", "IPv6Network", "IPv6Interface",
    "AddressValueError", "NetmaskValueError",
    "v4_int_to_packed", "v6_int_to_packed",
    "collapse_addresses", "summarize_address_range",
    "get_mixed_type_key",
]


class AddressValueError(ValueError):
    pass


class NetmaskValueError(ValueError):
    pass


def _parse_ipv4(text: str) -> int:
    parts = text.split(".")
    if len(parts) != 4:
        raise AddressValueError(
            "Expected 4 octets in " + repr(text))
    value = 0
    for part in parts:
        if len(part) == 0:
            raise AddressValueError(
                "Empty octet in " + repr(text))
        if len(part) > 1 and part[0] == "0":
            raise AddressValueError(
                "Leading zeros are not permitted in " +
                repr(text))
        for ch in part:
            if ch < "0" or ch > "9":
                raise AddressValueError(
                    "Only decimal digits permitted in " +
                    repr(part) + " in " + repr(text))
        octet = int(part)
        if octet > 255:
            raise AddressValueError(
                "Octet " + part + " (> 255) not permitted in " +
                repr(text))
        value = (value << 8) | octet
    return value


def _format_ipv4(value: int) -> str:
    return (str((value >> 24) & 255) + "." +
            str((value >> 16) & 255) + "." +
            str((value >> 8) & 255) + "." +
            str(value & 255))


def _hex(value: int, width: int = 0) -> str:
    digits = "0123456789abcdef"
    if value == 0:
        text = "0"
    else:
        chars: Any = []
        while value > 0:
            chars.append(digits[value & 15])
            value >>= 4
        chars.reverse()
        text = "".join(chars)
    while len(text) < width:
        text = "0" + text
    return text


def _parse_ipv6(text: str) -> int:
    if len(text) == 0:
        raise AddressValueError("Address cannot be empty")
    if text.count("::") > 1:
        raise AddressValueError(
            "At most one '::' permitted in " + repr(text))
    # Embedded IPv4 tail counts as two groups.
    tail_value: Any = None
    body = text
    if "." in text:
        cut = text.rfind(":")
        if cut < 0:
            raise AddressValueError(
                "Invalid IPv6 address " + repr(text))
        tail_value = _parse_ipv4(text[cut + 1:])
        body = text[:cut]
        if body.endswith(":") and not body.endswith("::"):
            body = body + ":"
    if "::" in body:
        left, right = body.split("::", 1)
        left_groups = [] if left == "" else left.split(":")
        right_groups = [] if right == "" else right.split(":")
        tail_groups = 2 if tail_value is not None else 0
        missing = 8 - len(left_groups) - len(right_groups) \
            - tail_groups
        if missing < 1:
            raise AddressValueError(
                "Too many groups in " + repr(text))
        groups: Any = []
        for group in left_groups:
            groups.append(group)
        for _i in range(missing):
            groups.append("0")
        for group in right_groups:
            groups.append(group)
    else:
        if body.startswith(":") or body.endswith(":"):
            raise AddressValueError(
                "Invalid IPv6 address " + repr(text))
        groups = body.split(":")
        tail_groups = 2 if tail_value is not None else 0
        if len(groups) + tail_groups != 8:
            raise AddressValueError(
                "Exactly 8 groups expected in " + repr(text))
    value = 0
    count = len(groups)
    for i in range(count):
        group = groups[i]
        if len(group) == 0 or len(group) > 4:
            raise AddressValueError(
                "Invalid group " + repr(group) + " in " +
                repr(text))
        for ch in group:
            if ch not in "0123456789abcdefABCDEF":
                raise AddressValueError(
                    "Only hex digits permitted in " +
                    repr(group) + " in " + repr(text))
        value = (value << 16) | int(group, 16)
    if tail_value is not None:
        value = (value << 32) | tail_value
    return value


def _ipv6_groups(value: int) -> Any:
    groups: Any = []
    for shift in (112, 96, 80, 64, 48, 32, 16, 0):
        groups.append((value >> shift) & 65535)
    return groups


def _format_ipv6(value: int) -> str:
    groups = _ipv6_groups(value)
    # Longest run of zero groups (length >= 2), first one wins.
    best_start = -1
    best_len = 0
    run_start = -1
    run_len = 0
    for i in range(8):
        if groups[i] == 0:
            if run_start < 0:
                run_start = i
                run_len = 1
            else:
                run_len += 1
            if run_len > best_len:
                best_start = run_start
                best_len = run_len
        else:
            run_start = -1
            run_len = 0
    if best_len < 2:
        best_start = -1
    parts: Any = []
    i = 0
    while i < 8:
        if i == best_start:
            parts.append("")
            if i == 0:
                parts.append("")
            i += best_len
            if i >= 8:
                parts.append("")
            continue
        parts.append(_hex(groups[i]))
        i += 1
    return ":".join(parts)


def v4_int_to_packed(address: int) -> bytes:
    if address < 0 or address > 4294967295:
        raise ValueError("IPv4 address out of range")
    return address.to_bytes(4, "big")


def v6_int_to_packed(address: int) -> bytes:
    if address < 0 or address >= (1 << 128):
        raise ValueError("IPv6 address out of range")
    return address.to_bytes(16, "big")


class _BaseAddress:
    version = 0
    max_prefixlen = 0

    def __init__(self, value: int):
        self._ip: Any = value

    def __int__(self) -> int:
        return self._ip

    def __index__(self) -> int:
        return self._ip

    def __hash__(self) -> int:
        return hash(self._ip)

    def __eq__(self, other: Any) -> Any:
        if not isinstance(other, _BaseAddress):
            return NotImplemented
        if self.version != other.version:
            return False
        return self._ip == other._ip

    def __ne__(self, other: Any) -> Any:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __lt__(self, other: Any) -> Any:
        if not isinstance(other, _BaseAddress):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Addresses are not of the same "
                            "version")
        return self._ip < other._ip

    def __le__(self, other: Any) -> Any:
        if not isinstance(other, _BaseAddress):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Addresses are not of the same "
                            "version")
        return self._ip <= other._ip

    def __gt__(self, other: Any) -> Any:
        if not isinstance(other, _BaseAddress):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Addresses are not of the same "
                            "version")
        return self._ip > other._ip

    def __ge__(self, other: Any) -> Any:
        if not isinstance(other, _BaseAddress):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Addresses are not of the same "
                            "version")
        return self._ip >= other._ip

    def __add__(self, other: Any) -> Any:
        if not isinstance(other, int):
            return NotImplemented
        if self.version == 4:
            return IPv4Address(self._ip + other)
        return IPv6Address(self._ip + other)

    def __sub__(self, other: Any) -> Any:
        if not isinstance(other, int):
            return NotImplemented
        if self.version == 4:
            return IPv4Address(self._ip - other)
        return IPv6Address(self._ip - other)

    def __repr__(self) -> str:
        return type(self).__name__ + "(" + repr(str(self)) + ")"

    @property
    def packed(self) -> bytes:
        return self._ip.to_bytes(self.max_prefixlen // 8, "big")

    def __str__(self) -> str:
        if self.version == 4:
            return _format_ipv4(self._ip)
        return _format_ipv6(self._ip)

    @property
    def exploded(self) -> str:
        if self.version == 4:
            return _format_ipv4(self._ip)
        return _format_ipv6(self._ip)

    @property
    def compressed(self) -> str:
        if self.version == 4:
            return _format_ipv4(self._ip)
        return _format_ipv6(self._ip)

    def _in_networks(self, networks: Any) -> bool:
        for network in networks:
            if self in network:
                return True
        return False


class IPv4Address(_BaseAddress):
    version = 4
    max_prefixlen = 32

    def __init__(self, address: Any):
        if isinstance(address, IPv4Address):
            value = address._ip
        elif isinstance(address, int):
            if address < 0 or address > 4294967295:
                raise AddressValueError(
                    "IPv4 address out of range: " +
                    repr(address))
            value = address
        elif isinstance(address, (bytes, bytearray)):
            if len(address) != 4:
                raise AddressValueError(
                    "IPv4 address must be 4 bytes")
            value = int.from_bytes(bytes(address), "big")
        elif isinstance(address, str):
            value = _parse_ipv4(address)
        else:
            raise TypeError(
                "IPv4Address() argument must be int, str or "
                "bytes, not " + type(address).__name__)
        self._ip: Any = value

    def __str__(self) -> str:
        return _format_ipv4(self._ip)

    @property
    def reverse_pointer(self) -> str:
        parts = _format_ipv4(self._ip).split(".")
        parts.reverse()
        return ".".join(parts) + ".in-addr.arpa"

    @property
    def is_unspecified(self) -> bool:
        return self._ip == 0

    @property
    def is_loopback(self) -> bool:
        return self in IPv4Network("127.0.0.0/8")

    @property
    def is_link_local(self) -> bool:
        return self in IPv4Network("169.254.0.0/16")

    @property
    def is_multicast(self) -> bool:
        return self in IPv4Network("224.0.0.0/4")

    @property
    def is_reserved(self) -> bool:
        return self in IPv4Network("240.0.0.0/4")

    @property
    def is_private(self) -> bool:
        networks: Any = [
            IPv4Network("0.0.0.0/8"), IPv4Network("10.0.0.0/8"),
            IPv4Network("127.0.0.0/8"),
            IPv4Network("169.254.0.0/16"),
            IPv4Network("172.16.0.0/12"),
            IPv4Network("192.0.0.0/24"),
            IPv4Network("192.0.0.170/31"),
            IPv4Network("192.0.2.0/24"),
            IPv4Network("192.168.0.0/16"),
            IPv4Network("198.18.0.0/15"),
            IPv4Network("198.51.100.0/24"),
            IPv4Network("203.0.113.0/24"),
            IPv4Network("240.0.0.0/4"),
            IPv4Network("255.255.255.255/32"),
        ]
        if not self._in_networks(networks):
            return False
        exceptions: Any = [IPv4Network("192.0.0.9/32"),
                           IPv4Network("192.0.0.10/32")]
        return not self._in_networks(exceptions)

    @property
    def is_global(self) -> bool:
        if self in IPv4Network("100.64.0.0/10"):
            return False
        return not self.is_private


class IPv6Address(_BaseAddress):
    version = 6
    max_prefixlen = 128

    def __init__(self, address: Any):
        self.scope_id: Any = None
        if isinstance(address, IPv6Address):
            value = address._ip
            self.scope_id = address.scope_id
        elif isinstance(address, int):
            if address < 0 or address >= (1 << 128):
                raise AddressValueError(
                    "IPv6 address out of range: " +
                    repr(address))
            value = address
        elif isinstance(address, (bytes, bytearray)):
            if len(address) != 16:
                raise AddressValueError(
                    "IPv6 address must be 16 bytes")
            value = int.from_bytes(bytes(address), "big")
        elif isinstance(address, str):
            text = address
            if "%" in text:
                text, scope = text.split("%", 1)
                if scope == "":
                    raise AddressValueError(
                        "Invalid IPv6 address " + repr(address))
                self.scope_id = scope
            value = _parse_ipv6(text)
        else:
            raise TypeError(
                "IPv6Address() argument must be int, str or "
                "bytes, not " + type(address).__name__)
        self._ip: Any = value

    def __str__(self) -> str:
        text = _format_ipv6(self._ip)
        if self.scope_id is not None:
            text = text + "%" + self.scope_id
        return text

    @property
    def exploded(self) -> str:
        parts: Any = []
        for group in _ipv6_groups(self._ip):
            parts.append(_hex(group, 4))
        text = ":".join(parts)
        if self.scope_id is not None:
            text = text + "%" + self.scope_id
        return text

    @property
    def compressed(self) -> str:
        text = _format_ipv6(self._ip)
        if self.scope_id is not None:
            text = text + "%" + self.scope_id
        return text

    @property
    def reverse_pointer(self) -> str:
        digits = _hex(self._ip, 32)
        chars: Any = []
        for ch in digits:
            chars.append(ch)
        chars.reverse()
        return ".".join(chars) + ".ip6.arpa"

    @property
    def ipv4_mapped(self) -> Any:
        if self._ip >> 32 == 65535:
            return IPv4Address(self._ip & 4294967295)
        return None

    @property
    def sixtofour(self) -> Any:
        if self._ip >> 112 == 8194:
            return IPv4Address((self._ip >> 80) & 4294967295)
        return None

    @property
    def teredo(self) -> Any:
        if self._ip >> 96 == 536936448:
            server = IPv4Address((self._ip >> 64) & 4294967295)
            client = IPv4Address(
                (self._ip & 4294967295) ^ 4294967295)
            return (server, client)
        return None

    @property
    def is_unspecified(self) -> bool:
        return self._ip == 0

    @property
    def is_loopback(self) -> bool:
        return self._ip == 1

    @property
    def is_link_local(self) -> bool:
        return self in IPv6Network("fe80::/10")

    @property
    def is_site_local(self) -> bool:
        return self in IPv6Network("fec0::/10")

    @property
    def is_multicast(self) -> bool:
        return self in IPv6Network("ff00::/8")

    @property
    def is_reserved(self) -> bool:
        networks: Any = [
            IPv6Network("::/8"), IPv6Network("100::/8"),
            IPv6Network("200::/7"), IPv6Network("400::/6"),
            IPv6Network("800::/5"), IPv6Network("1000::/4"),
            IPv6Network("4000::/3"), IPv6Network("6000::/3"),
            IPv6Network("8000::/3"), IPv6Network("a000::/3"),
            IPv6Network("c000::/3"), IPv6Network("e000::/4"),
            IPv6Network("f000::/5"), IPv6Network("f800::/6"),
            IPv6Network("fe00::/9"),
        ]
        return self._in_networks(networks)

    @property
    def is_private(self) -> bool:
        mapped: Any = self.ipv4_mapped
        if mapped is not None:
            return mapped.is_private
        networks: Any = [
            IPv6Network("::1/128"), IPv6Network("::/128"),
            IPv6Network("::ffff:0:0/96"),
            IPv6Network("64:ff9b:1::/48"),
            IPv6Network("100::/64"), IPv6Network("2001::/23"),
            IPv6Network("2001:db8::/32"),
            IPv6Network("2002::/16"), IPv6Network("fc00::/7"),
            IPv6Network("fe80::/10"),
        ]
        if not self._in_networks(networks):
            return False
        exceptions: Any = [
            IPv6Network("2001:1::1/128"),
            IPv6Network("2001:1::2/128"),
            IPv6Network("2001:3::/32"),
            IPv6Network("2001:4:112::/48"),
            IPv6Network("2001:20::/28"),
            IPv6Network("2001:30::/28"),
        ]
        return not self._in_networks(exceptions)

    @property
    def is_global(self) -> bool:
        mapped: Any = self.ipv4_mapped
        if mapped is not None:
            return mapped.is_global
        return not self.is_private


def _split_addr_prefix(address: Any, max_prefixlen: int) -> Any:
    # Returns (addr_part, prefix_part or None).
    if isinstance(address, tuple):
        if len(address) != 2:
            raise ValueError(
                "Expected 2 values in address tuple")
        return (address[0], address[1])
    if isinstance(address, str) and "/" in address:
        addr, prefix = address.rsplit("/", 1)
        return (addr, prefix)
    return (address, None)


def _prefixlen_from_mask(mask_value: int, max_prefixlen: int,
                         original: Any) -> int:
    # mask_value is the netmask as int; must be contiguous ones.
    inverted = (~mask_value) & ((1 << max_prefixlen) - 1)
    if inverted & (inverted + 1) != 0:
        raise NetmaskValueError(
            "Netmask " + repr(original) + " is not contiguous")
    return max_prefixlen - inverted.bit_length()


class _BaseNetwork:
    version = 0
    max_prefixlen = 0
    _address_class: Any = None

    def _setup(self, address_value: int, prefixlen: int,
               strict: bool, original: Any) -> None:
        if prefixlen < 0 or prefixlen > self.max_prefixlen:
            raise NetmaskValueError(
                "Prefix length " + str(prefixlen) +
                " out of range")
        host_bits = self.max_prefixlen - prefixlen
        netmask_value = ((1 << self.max_prefixlen) - 1) ^ \
            ((1 << host_bits) - 1)
        network_value = address_value & netmask_value
        if strict and network_value != address_value:
            raise ValueError(
                str(original) + " has host bits set")
        self._network_value: Any = network_value
        self._prefixlen: Any = prefixlen
        self._netmask_value: Any = netmask_value

    @property
    def network_address(self) -> Any:
        return self._address_class(self._network_value)

    @property
    def broadcast_address(self) -> Any:
        host_bits = self.max_prefixlen - self._prefixlen
        return self._address_class(
            self._network_value | ((1 << host_bits) - 1))

    @property
    def netmask(self) -> Any:
        return self._address_class(self._netmask_value)

    @property
    def hostmask(self) -> Any:
        return self._address_class(
            ((1 << self.max_prefixlen) - 1) ^ self._netmask_value)

    @property
    def prefixlen(self) -> int:
        return self._prefixlen

    @property
    def num_addresses(self) -> int:
        return 1 << (self.max_prefixlen - self._prefixlen)

    @property
    def with_prefixlen(self) -> str:
        return str(self.network_address) + "/" + \
            str(self._prefixlen)

    @property
    def with_netmask(self) -> str:
        return str(self.network_address) + "/" + str(self.netmask)

    @property
    def with_hostmask(self) -> str:
        return str(self.network_address) + "/" + \
            str(self.hostmask)

    @property
    def exploded(self) -> str:
        return self.network_address.exploded + "/" + \
            str(self._prefixlen)

    @property
    def compressed(self) -> str:
        return self.with_prefixlen

    @property
    def reverse_pointer(self) -> str:
        return self.network_address.reverse_pointer

    def __str__(self) -> str:
        return str(self.network_address) + "/" + \
            str(self._prefixlen)

    def __repr__(self) -> str:
        return type(self).__name__ + "(" + repr(str(self)) + ")"

    def __hash__(self) -> int:
        return hash(self._network_value ^ self._netmask_value)

    def __eq__(self, other: Any) -> Any:
        if not isinstance(other, _BaseNetwork):
            return NotImplemented
        return (self.version == other.version and
                self._network_value == other._network_value and
                self._prefixlen == other._prefixlen)

    def __ne__(self, other: Any) -> Any:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __lt__(self, other: Any) -> Any:
        if not isinstance(other, _BaseNetwork):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        if self._network_value != other._network_value:
            return self._network_value < other._network_value
        return self._netmask_value < other._netmask_value

    def __le__(self, other: Any) -> Any:
        if not isinstance(other, _BaseNetwork):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        if self._network_value != other._network_value:
            return self._network_value < other._network_value
        return self._netmask_value <= other._netmask_value

    def __gt__(self, other: Any) -> Any:
        if not isinstance(other, _BaseNetwork):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        if self._network_value != other._network_value:
            return self._network_value > other._network_value
        return self._netmask_value > other._netmask_value

    def __ge__(self, other: Any) -> Any:
        if not isinstance(other, _BaseNetwork):
            return NotImplemented
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        if self._network_value != other._network_value:
            return self._network_value > other._network_value
        return self._netmask_value >= other._netmask_value

    def __contains__(self, other: Any) -> bool:
        if isinstance(other, _BaseNetwork):
            return False
        if not isinstance(other, _BaseAddress):
            raise TypeError("Argument must be an address")
        if self.version != other.version:
            return False
        return (other._ip & self._netmask_value) == \
            self._network_value

    def __iter__(self) -> Any:
        value = self._network_value
        last = int(self.broadcast_address)
        while value <= last:
            yield self._address_class(value)
            value += 1

    def __getitem__(self, index: Any) -> Any:
        if not isinstance(index, int):
            raise TypeError("Network indices must be integers")
        last = int(self.broadcast_address)
        if index >= 0:
            value = self._network_value + index
            if value > last:
                raise IndexError("address out of range")
            return self._address_class(value)
        value = last + index + 1
        if value < self._network_value:
            raise IndexError("address out of range")
        return self._address_class(value)

    def hosts(self) -> Any:
        first = self._network_value
        last = int(self.broadcast_address)
        if self.num_addresses > 2:
            first += 1
            if self.version == 4:
                last -= 1
        value = first
        while value <= last:
            yield self._address_class(value)
            value += 1

    def overlaps(self, other: Any) -> bool:
        if self.version != other.version:
            return False
        return (self.network_address in other or
                self.broadcast_address in other or
                other.network_address in self or
                other.broadcast_address in self)

    def subnet_of(self, other: Any) -> bool:
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        return (self.network_address in other and
                self.broadcast_address in other)

    def supernet_of(self, other: Any) -> bool:
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        return (other.network_address in self and
                other.broadcast_address in self)

    def subnets(self, prefixlen_diff: int = 1,
                new_prefix: Any = None) -> Any:
        if new_prefix is not None:
            if prefixlen_diff != 1:
                raise ValueError(
                    "cannot set prefixlen_diff and new_prefix")
            if new_prefix < self._prefixlen:
                raise ValueError(
                    "new prefix must be longer")
            prefixlen_diff = new_prefix - self._prefixlen
        if prefixlen_diff < 0:
            raise ValueError("prefixlen_diff must be >= 0")
        new_len = self._prefixlen + prefixlen_diff
        if new_len > self.max_prefixlen:
            raise ValueError(
                "new prefix length is too long")
        step = 1 << (self.max_prefixlen - new_len)
        value = self._network_value
        last = int(self.broadcast_address)
        while value <= last:
            if self.version == 4:
                yield IPv4Network((value, new_len))
            else:
                yield IPv6Network((value, new_len))
            value += step

    def supernet(self, prefixlen_diff: int = 1,
                 new_prefix: Any = None) -> Any:
        if new_prefix is not None:
            if prefixlen_diff != 1:
                raise ValueError(
                    "cannot set prefixlen_diff and new_prefix")
            if new_prefix > self._prefixlen:
                raise ValueError(
                    "new prefix must be shorter")
            prefixlen_diff = self._prefixlen - new_prefix
        if prefixlen_diff < 0:
            raise ValueError("prefixlen_diff must be >= 0")
        new_len = self._prefixlen - prefixlen_diff
        if new_len < 0:
            raise ValueError(
                "new prefix length is too short")
        if self.version == 4:
            return IPv4Network(
                (self._network_value, new_len), strict=False)
        return IPv6Network(
            (self._network_value, new_len), strict=False)

    def address_exclude(self, other: Any) -> Any:
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        if not other.subnet_of(self):
            raise ValueError(
                str(other) + " is not contained in " + str(self))
        if self == other:
            return
        for subnet in self.subnets():
            if subnet == other:
                continue
            if other.subnet_of(subnet):
                for part in subnet.address_exclude(other):
                    yield part
            else:
                yield subnet

    def compare_networks(self, other: Any) -> int:
        if self.version != other.version:
            raise TypeError("Networks are not of the same "
                            "version")
        if self._network_value < other._network_value:
            return -1
        if self._network_value > other._network_value:
            return 1
        if self._netmask_value < other._netmask_value:
            return -1
        if self._netmask_value > other._netmask_value:
            return 1
        return 0

    @property
    def is_unspecified(self) -> bool:
        return (self.network_address.is_unspecified and
                self.broadcast_address.is_unspecified)

    @property
    def is_loopback(self) -> bool:
        return (self.network_address.is_loopback and
                self.broadcast_address.is_loopback)

    @property
    def is_link_local(self) -> bool:
        return (self.network_address.is_link_local and
                self.broadcast_address.is_link_local)

    @property
    def is_multicast(self) -> bool:
        return (self.network_address.is_multicast and
                self.broadcast_address.is_multicast)

    @property
    def is_reserved(self) -> bool:
        return (self.network_address.is_reserved and
                self.broadcast_address.is_reserved)

    @property
    def is_private(self) -> bool:
        return (self.network_address.is_private and
                self.broadcast_address.is_private)

    @property
    def is_global(self) -> bool:
        return (self.network_address.is_global and
                self.broadcast_address.is_global)


class IPv4Network(_BaseNetwork):
    version = 4
    max_prefixlen = 32
    _address_class: Any = IPv4Address

    def __init__(self, address: Any, strict: bool = True):
        addr, prefix = _split_addr_prefix(address, 32)
        if isinstance(addr, IPv4Address):
            value = addr._ip
        elif isinstance(addr, int):
            value = IPv4Address(addr)._ip
        elif isinstance(addr, (bytes, bytearray)):
            value = IPv4Address(addr)._ip
        elif isinstance(addr, str):
            value = _parse_ipv4(addr)
        else:
            raise TypeError(
                "IPv4Network() argument must be int, str, "
                "bytes or tuple")
        if prefix is None:
            prefixlen = 32
        elif isinstance(prefix, int):
            prefixlen = prefix
        elif isinstance(prefix, str):
            if "." in prefix:
                mask_value = _parse_ipv4(prefix)
                # Dotted form starting with 0 is a hostmask.
                if prefix.split(".")[0] == "0" and \
                        mask_value != 0:
                    mask_value = 4294967295 ^ mask_value
                prefixlen = _prefixlen_from_mask(
                    mask_value, 32, prefix)
            else:
                try:
                    prefixlen = int(prefix)
                except ValueError:
                    raise NetmaskValueError(
                        "Invalid prefix " + repr(prefix))
        else:
            raise NetmaskValueError(
                "Invalid prefix " + repr(prefix))
        self._setup(value, prefixlen, strict, address)


class IPv6Network(_BaseNetwork):
    version = 6
    max_prefixlen = 128
    _address_class: Any = IPv6Address

    def __init__(self, address: Any, strict: bool = True):
        addr, prefix = _split_addr_prefix(address, 128)
        if isinstance(addr, IPv6Address):
            value = addr._ip
        elif isinstance(addr, int):
            value = IPv6Address(addr)._ip
        elif isinstance(addr, (bytes, bytearray)):
            value = IPv6Address(addr)._ip
        elif isinstance(addr, str):
            text = addr
            if "%" in text:
                text = text.split("%", 1)[0]
            value = _parse_ipv6(text)
        else:
            raise TypeError(
                "IPv6Network() argument must be int, str, "
                "bytes or tuple")
        if prefix is None:
            prefixlen = 128
        elif isinstance(prefix, int):
            prefixlen = prefix
        elif isinstance(prefix, str):
            if ":" in prefix:
                mask_value = _parse_ipv6(prefix)
                prefixlen = _prefixlen_from_mask(
                    mask_value, 128, prefix)
            else:
                try:
                    prefixlen = int(prefix)
                except ValueError:
                    raise NetmaskValueError(
                        "Invalid prefix " + repr(prefix))
        else:
            raise NetmaskValueError(
                "Invalid prefix " + repr(prefix))
        self._setup(value, prefixlen, strict, address)

    @property
    def is_site_local(self) -> bool:
        return (self.network_address.is_site_local and
                self.broadcast_address.is_site_local)


class IPv4Interface(IPv4Address):
    def __init__(self, address: Any):
        addr, prefix = _split_addr_prefix(address, 32)
        IPv4Address.__init__(self, addr)
        if prefix is None:
            network = IPv4Network((self._ip, 32), strict=False)
        else:
            network = IPv4Network((self._ip, prefix),
                                  strict=False)
        self.network: Any = network
        self.netmask: Any = network.netmask
        self._prefixlen: Any = network.prefixlen

    @property
    def ip(self) -> Any:
        return IPv4Address(self._ip)

    @property
    def hostmask(self) -> Any:
        return self.network.hostmask

    @property
    def with_prefixlen(self) -> str:
        return str(self.ip) + "/" + str(self._prefixlen)

    @property
    def with_netmask(self) -> str:
        return str(self.ip) + "/" + str(self.netmask)

    @property
    def with_hostmask(self) -> str:
        return str(self.ip) + "/" + str(self.hostmask)

    def __str__(self) -> str:
        return self.with_prefixlen

    def __eq__(self, other: Any) -> Any:
        result: Any = IPv4Address.__eq__(self, other)
        if result is NotImplemented or not result:
            return result
        other_network: Any = getattr(other, "network", None)
        if other_network is None:
            return False
        return self.network == other_network

    def __hash__(self) -> int:
        return hash((self._ip, self._prefixlen,
                     int(self.network.network_address)))


class IPv6Interface(IPv6Address):
    def __init__(self, address: Any):
        addr, prefix = _split_addr_prefix(address, 128)
        IPv6Address.__init__(self, addr)
        if prefix is None:
            network = IPv6Network((self._ip, 128), strict=False)
        else:
            network = IPv6Network((self._ip, prefix),
                                  strict=False)
        self.network: Any = network
        self.netmask: Any = network.netmask
        self._prefixlen: Any = network.prefixlen

    @property
    def ip(self) -> Any:
        result = IPv6Address(self._ip)
        result.scope_id = self.scope_id
        return result

    @property
    def hostmask(self) -> Any:
        return self.network.hostmask

    @property
    def with_prefixlen(self) -> str:
        return str(self.ip) + "/" + str(self._prefixlen)

    @property
    def with_netmask(self) -> str:
        return str(self.ip) + "/" + str(self.netmask)

    @property
    def with_hostmask(self) -> str:
        return str(self.ip) + "/" + str(self.hostmask)

    def __str__(self) -> str:
        return self.with_prefixlen

    def __eq__(self, other: Any) -> Any:
        result: Any = IPv6Address.__eq__(self, other)
        if result is NotImplemented or not result:
            return result
        other_network: Any = getattr(other, "network", None)
        if other_network is None:
            return False
        return self.network == other_network

    def __hash__(self) -> int:
        return hash((self._ip, self._prefixlen,
                     int(self.network.network_address)))


def ip_address(address: Any) -> Any:
    if isinstance(address, (IPv4Address, IPv6Address)):
        return address
    if isinstance(address, int):
        if address < 0:
            raise ValueError("IP address out of range")
        if address <= 4294967295:
            return IPv4Address(address)
        return IPv6Address(address)
    if isinstance(address, (bytes, bytearray)):
        if len(address) == 4:
            return IPv4Address(address)
        if len(address) == 16:
            return IPv6Address(address)
        raise ValueError(
            "IP address must be 4 or 16 bytes")
    if isinstance(address, str):
        try:
            if ":" in address:
                return IPv6Address(address)
            return IPv4Address(address)
        except ValueError:
            raise ValueError(
                repr(address) + " does not appear to be an "
                "IPv4 or IPv6 address")
    raise TypeError(
        "ip_address() argument must be int, str or bytes")


def ip_network(address: Any, strict: bool = True) -> Any:
    if isinstance(address, (IPv4Network, IPv6Network)):
        if strict:
            return address
        if isinstance(address, IPv6Network):
            return IPv6Network(
                (int(address.network_address),
                 address.prefixlen), strict=False)
        return IPv4Network(
            (int(address.network_address), address.prefixlen),
            strict=False)
    if isinstance(address, IPv4Address):
        return IPv4Network(address, strict=strict)
    if isinstance(address, IPv6Address):
        return IPv6Network(address, strict=strict)
    if isinstance(address, tuple):
        addr = address[0]
        if isinstance(addr, IPv6Address) or \
                (isinstance(addr, str) and ":" in addr) or \
                (isinstance(addr, (bytes, bytearray)) and
                 len(addr) == 16):
            return IPv6Network(address, strict=strict)
        return IPv4Network(address, strict=strict)
    if isinstance(address, str):
        addr = address.split("/", 1)[0]
        if ":" in addr:
            return IPv6Network(address, strict=strict)
        return IPv4Network(address, strict=strict)
    if isinstance(address, (bytes, bytearray)):
        if len(address) == 16:
            return IPv6Network(address, strict=strict)
        return IPv4Network(address, strict=strict)
    if isinstance(address, int):
        return IPv4Network(address, strict=strict)
    raise TypeError(
        "ip_network() argument must be int, str, bytes or tuple")


def ip_interface(address: Any) -> Any:
    if isinstance(address, (IPv4Interface, IPv6Interface)):
        return address
    if isinstance(address, IPv6Address):
        return IPv6Interface(address)
    if isinstance(address, IPv4Address):
        return IPv4Interface(address)
    if isinstance(address, tuple):
        addr = address[0]
        if isinstance(addr, IPv6Address) or \
                (isinstance(addr, str) and ":" in addr):
            return IPv6Interface(address)
        return IPv4Interface(address)
    if isinstance(address, str):
        addr = address.split("/", 1)[0]
        if ":" in addr:
            return IPv6Interface(address)
        return IPv4Interface(address)
    if isinstance(address, int):
        return IPv4Interface(address)
    if isinstance(address, (bytes, bytearray)):
        if len(address) == 16:
            return IPv6Interface(address)
        return IPv4Interface(address)
    raise TypeError(
        "ip_interface() argument must be int, str, bytes or "
        "tuple")


def get_mixed_type_key(address: Any) -> Any:
    return (address.version, address)


def collapse_addresses(addresses: Any) -> Any:
    networks: Any = []
    for item in addresses:
        if isinstance(item, (IPv4Address, IPv6Address)) and \
                not isinstance(item, (IPv4Interface,
                                      IPv6Interface)):
            networks.append(ip_network(item))
        else:
            networks.append(item)
    if len(networks) == 0:
        return
    version = networks[0].version
    for network in networks:
        if network.version != version:
            raise TypeError(
                "collapse_addresses() cannot mix IPv4 and "
                "IPv6")
    networks.sort()
    merged: Any = []
    for network in networks:
        if len(merged) > 0 and network.subnet_of(merged[-1]):
            continue
        merged.append(network)
        # Merge adjacent equal-size siblings repeatedly.
        while len(merged) >= 2:
            last: Any = merged[-1]
            prev: Any = merged[-2]
            if last.prefixlen != prev.prefixlen or \
                    last.prefixlen == 0:
                break
            parent: Any = prev.supernet()
            if not last.subnet_of(parent):
                break
            merged.pop()
            merged.pop()
            merged.append(parent)
    for network in merged:
        yield network


def summarize_address_range(first: Any, last: Any) -> Any:
    if first.version != last.version:
        raise TypeError("Addresses are not of the same version")
    if int(last) < int(first):
        raise ValueError(
            "last address must not be before first address")
    max_prefixlen = first.max_prefixlen
    network_class: Any = IPv4Network if first.version == 4 \
        else IPv6Network
    value = int(first)
    end = int(last)
    while value <= end:
        # Largest aligned block starting at value.
        if value == 0:
            alignment = max_prefixlen
        else:
            alignment = 0
            probe = value
            while probe & 1 == 0 and alignment < max_prefixlen:
                alignment += 1
                probe >>= 1
        remaining = end - value + 1
        size_bits = remaining.bit_length() - 1
        block_bits = alignment if alignment < size_bits \
            else size_bits
        prefixlen = max_prefixlen - block_bits
        yield network_class((value, prefixlen))
        value += 1 << block_bits
'''

_ATEXIT = r'''
# atexit subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used and its callbacks are run
# by the embedded-interpreter exit hook).
#
# register()/unregister() with LIFO execution at process exit,
# including sys.exit()/SystemExit paths and unhandled-exception
# exits (the compiler registers a C atexit handler that calls
# _run_exitfuncs).  os._exit() does not run callbacks, matching
# CPython.  Exceptions in callbacks are reported on stderr and
# do not stop the remaining callbacks or change the exit code;
# unlike CPython no traceback is printed.
import sys
from typing import Any

_callbacks: Any = []
_running = False


def register(func: Any, *args: list[Any],
             **kwargs: dict[str, Any]) -> Any:
    if not callable(func):
        raise TypeError("the first argument must be callable")
    stored_args: Any = []
    for arg in args:
        stored_args.append(arg)
    stored_kwargs: Any = {}
    for key in kwargs:
        stored_kwargs[key] = kwargs[key]
    _callbacks.append((func, tuple(stored_args), stored_kwargs))
    return func


def unregister(func: Any) -> None:
    kept: Any = []
    for entry in _callbacks:
        if entry[0] is not func and entry[0] != func:
            kept.append(entry)
    _callbacks.clear()
    for entry in kept:
        _callbacks.append(entry)
    return None


def _run_exitfuncs() -> None:
    global _running
    if _running:
        return None
    _running = True
    try:
        while len(_callbacks) > 0:
            entry: Any = _callbacks.pop()
            func: Any = entry[0]
            try:
                func(*entry[1], **entry[2])
            except BaseException as exc:
                name: Any = getattr(func, "__name__", None)
                if name is None:
                    label = repr(func)
                else:
                    label = "<function " + str(name) + ">"
                print("Exception ignored in atexit callback: " +
                      label, file=sys.stderr)
                print(type(exc).__name__ + ": " + str(exc),
                      file=sys.stderr)
    finally:
        _running = False
    return None


def _ncallbacks() -> int:
    return len(_callbacks)
'''

_IMPORTLIB = r'''
# importlib subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# import_module() resolves modules compiled into the program
# (local modules/packages and embedded shim modules) through a
# compiler-generated registry: importing a module runs its
# initializer if needed and returns a module object whose
# attributes are a snapshot of the module namespace taken at
# import time (refreshed on each import_module call; writing to
# the module object does not write back into compiled globals).
# Modules that are not part of the compiled program cannot be
# loaded standalone: import_module raises ModuleNotFoundError
# and find_spec returns None, exactly like a missing module in
# CPython.  Dynamic loading of arbitrary .py files needs --ffi.
import _pyaot_import
import types
from typing import Any

__all__ = ["import_module", "invalidate_caches", "reload"]

_cache: Any = {}


class _Module(types.ModuleType):
    def __init__(self, name: str, attrs: Any):
        types.ModuleType.__init__(self, name)
        for key in attrs:
            setattr(self, key, attrs[key])
        self.__name__: Any = name
        self._mod_name: Any = name

    def __repr__(self) -> str:
        origin: Any = getattr(self, "__file__", None)
        if origin:
            return ("<module " + repr(self._mod_name) +
                    " from " + repr(origin) + ">")
        return "<module " + repr(self._mod_name) + ">"

    def __str__(self) -> str:
        origin: Any = getattr(self, "__file__", None)
        if origin:
            return ("<module " + repr(self._mod_name) +
                    " from " + repr(origin) + ">")
        return "<module " + repr(self._mod_name) + ">"


def _resolve_name(name: str, package: Any) -> str:
    if not name.startswith("."):
        return name
    if not package:
        raise TypeError(
            "the 'package' argument is required to perform a "
            "relative import for " + repr(name))
    level = 0
    while level < len(name) and name[level] == ".":
        level += 1
    rest = name[level:]
    parts = package.split(".")
    if level > len(parts):
        raise ImportError(
            "attempted relative import beyond top-level package")
    base = parts[:len(parts) - level + 1]
    if rest:
        base.append(rest)
    return ".".join(base)


def _make_module(name: str, attrs: Any) -> Any:
    module: Any = _cache.get(name)
    if module is None:
        module = _Module(name, attrs)
        _cache[name] = module
    else:
        for key in attrs:
            setattr(module, key, attrs[key])
    return module


def import_module(name: str, package: Any = None) -> Any:
    if not isinstance(name, str):
        raise TypeError("import_module() argument must be str")
    absolute = _resolve_name(name, package)
    # Import parent packages first, like CPython; a missing
    # parent is reported with the parent name.
    parts = absolute.split(".")
    for i in range(1, len(parts)):
        parent = ".".join(parts[:i])
        if _pyaot_import.info(parent) is None:
            error = ModuleNotFoundError(
                "No module named " + repr(parent))
            raise error
        _make_module(parent, _pyaot_import.lookup(parent))
    attrs: Any = _pyaot_import.lookup(absolute)
    if attrs is None:
        error = ModuleNotFoundError(
            "No module named " + repr(absolute))
        raise error
    return _make_module(absolute, attrs)


def invalidate_caches() -> None:
    return None


def reload(module: Any) -> Any:
    name: Any = getattr(module, "__name__", None)
    if name is None:
        raise TypeError("reload() argument must be a module")
    attrs: Any = _pyaot_import.lookup(name)
    if attrs is None:
        raise ModuleNotFoundError(
            "No module named " + repr(name))
    for key in attrs:
        setattr(module, key, attrs[key])
    _cache[name] = module
    return module
'''

_IMPORTLIB_UTIL = r'''
# importlib.util subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# find_spec() reports modules compiled into the program.
# spec_from_file_location() builds a spec, but executing an
# arbitrary .py file standalone is not supported: the loader's
# exec_module raises NotImplementedError (use --ffi for dynamic
# loading).  module_from_spec() creates an empty module object.
import _pyaot_import
import importlib
import os
import types
from typing import Any

MAGIC_NUMBER = b"\x00\x00\x00\x00"


class _SourceLoader:
    def __init__(self, name: str, path: Any):
        self.name: Any = name
        self.path: Any = path

    def create_module(self, spec: Any) -> Any:
        return None

    def exec_module(self, module: Any) -> None:
        raise NotImplementedError(
            "pyaot: dynamic loading of .py files is not "
            "supported standalone; use --ffi")

    def get_source(self, name: str) -> Any:
        if self.path is None:
            return None
        try:
            with open(self.path, "r") as handle:
                return handle.read()
        except OSError:
            return None

    def get_filename(self, name: str) -> Any:
        return self.path

    def is_package(self, name: str) -> bool:
        if self.path is None:
            return False
        return os.path.basename(self.path) == "__init__.py"

    def __repr__(self) -> str:
        return ("<_pyaot SourceLoader name=" + repr(self.name) +
                " path=" + repr(self.path) + ">")


class ModuleSpec:
    def __init__(self, name: str, loader: Any,
                 origin: Any = None,
                 submodule_search_locations: Any = None):
        self.name: Any = name
        self.loader: Any = loader
        self.origin: Any = origin
        self.submodule_search_locations: Any = \
            submodule_search_locations
        if "." in name:
            self.parent: Any = name.rsplit(".", 1)[0]
        else:
            self.parent = ""
        self.has_location: Any = origin is not None
        self.cached: Any = None
        self.loader_state: Any = None

    def __repr__(self) -> str:
        parts: Any = ["name=" + repr(self.name),
                      "loader=" + repr(self.loader)]
        if self.origin is not None:
            parts.append("origin=" + repr(self.origin))
        if self.submodule_search_locations is not None:
            parts.append(
                "submodule_search_locations=" +
                repr(self.submodule_search_locations))
        return "ModuleSpec(" + ", ".join(parts) + ")"


def resolve_name(name: str, package: Any) -> str:
    return importlib._resolve_name(name, package)


def find_spec(name: str, package: Any = None) -> Any:
    absolute = resolve_name(name, package)
    parts = absolute.split(".")
    for i in range(1, len(parts)):
        parent = ".".join(parts[:i])
        if _pyaot_import.info(parent) is None:
            error = ModuleNotFoundError(
                "No module named " + repr(parent))
            raise error
    info: Any = _pyaot_import.info(absolute)
    if info is None:
        return None
    origin: Any = info.get("origin")
    locations: Any = info.get("submodule_search_locations")
    loader: Any = None
    if origin is not None:
        loader = _SourceLoader(absolute, origin)
    return ModuleSpec(absolute, loader, origin=origin,
                      submodule_search_locations=locations)


def spec_from_loader(name: str, loader: Any,
                     origin: Any = None,
                     is_package: Any = None) -> Any:
    locations: Any = None
    if is_package:
        locations = []
    return ModuleSpec(name, loader, origin=origin,
                      submodule_search_locations=locations)


def spec_from_file_location(name: str, location: Any = None,
                            submodule_search_locations: Any = None,
                            loader: Any = None) -> Any:
    if loader is None:
        loader = _SourceLoader(name, location)
    return ModuleSpec(
        name, loader, origin=location,
        submodule_search_locations=submodule_search_locations)


def module_from_spec(spec: Any) -> Any:
    module: Any = None
    loader: Any = getattr(spec, "loader", None)
    if loader is not None:
        create: Any = getattr(loader, "create_module", None)
        if create is not None:
            module = create(spec)
    if module is None:
        module = importlib._Module(spec.name, {})
    module.__name__ = spec.name
    module.__loader__ = loader
    module.__package__ = spec.parent
    module.__spec__ = spec
    if spec.submodule_search_locations is not None:
        module.__path__ = spec.submodule_search_locations
    if spec.origin is not None:
        module.__file__ = spec.origin
        module.__cached__ = spec.cached
    return module


def cache_from_source(path: str, debug_override: Any = None,
                      optimization: Any = None) -> str:
    directory = os.path.dirname(path)
    filename = os.path.basename(path)
    stem = filename
    if filename.endswith(".py"):
        stem = filename[:-3]
    tag = "pyaot"
    if optimization:
        tag = tag + ".opt-" + str(optimization)
    cache_name = stem + "." + tag + ".pyc"
    if directory:
        return os.path.join(directory, "__pycache__", cache_name)
    return os.path.join("__pycache__", cache_name)


def source_from_cache(path: str) -> str:
    directory = os.path.dirname(path)
    filename = os.path.basename(path)
    stem = filename.split(".", 1)[0]
    if os.path.basename(directory) == "__pycache__":
        directory = os.path.dirname(directory)
    if directory:
        return os.path.join(directory, stem + ".py")
    return stem + ".py"


def decode_source(source_bytes: Any) -> str:
    if isinstance(source_bytes, str):
        return source_bytes
    return bytes(source_bytes).decode("utf-8")
'''

_IMPORTLIB_METADATA = r'''
# importlib.metadata subset (embedded pyaot shim, standalone
# only; under --ffi the real stdlib module is used, including
# bundled distribution metadata).
#
# A standalone compiled program has no installed distributions,
# so the registry is empty: version()/distribution() raise
# PackageNotFoundError, distributions() is empty and
# entry_points() has no entries.  The Distribution/EntryPoint
# classes implement the usual attribute surface for values
# constructed directly.
from typing import Any


class PackageNotFoundError(ModuleNotFoundError):
    def __init__(self, name: Any = None):
        self.name: Any = name
        if name is None:
            message = "No package metadata was found"
        else:
            message = ("No package metadata was found for " +
                       str(name))
        super().__init__(message)


class EntryPoint:
    def __init__(self, name: str, value: str, group: str):
        self.name: Any = name
        self.value: Any = value
        self.group: Any = group

    @property
    def module(self) -> str:
        return self.value.split(":", 1)[0].strip()

    @property
    def attr(self) -> Any:
        if ":" not in self.value:
            return None
        return self.value.split(":", 1)[1].strip()

    @property
    def extras(self) -> Any:
        return []

    def load(self) -> Any:
        import importlib
        module: Any = importlib.import_module(self.module)
        result: Any = module
        attr: Any = self.attr
        if attr:
            for part in attr.split("."):
                result = getattr(result, part)
        return result

    def __repr__(self) -> str:
        return ("EntryPoint(name=" + repr(self.name) +
                ", value=" + repr(self.value) +
                ", group=" + repr(self.group) + ")")


class EntryPoints:
    def __init__(self, points: Any = None):
        stored: Any = []
        if points is not None:
            for point in points:
                stored.append(point)
        self._points: Any = stored

    def select(self, **params: dict[str, Any]) -> Any:
        result: Any = []
        for point in self._points:
            matches = True
            for key in params:
                if getattr(point, key, None) != params[key]:
                    matches = False
            if matches:
                result.append(point)
        return EntryPoints(result)

    @property
    def names(self) -> Any:
        result: Any = []
        for point in self._points:
            result.append(point.name)
        return result

    @property
    def groups(self) -> Any:
        result: Any = []
        for point in self._points:
            if point.group not in result:
                result.append(point.group)
        return result

    def __iter__(self) -> Any:
        for point in self._points:
            yield point

    def __len__(self) -> int:
        return len(self._points)

    def __getitem__(self, index: Any) -> Any:
        return self._points[index]

    def __repr__(self) -> str:
        return "EntryPoints(" + repr(self._points) + ")"


class _Metadata:
    def __init__(self, values: Any = None):
        stored: Any = {}
        if values is not None:
            for key in values:
                stored[key] = values[key]
        self._values: Any = stored

    def __getitem__(self, key: str) -> Any:
        for stored_key in self._values:
            if stored_key.lower() == key.lower():
                return self._values[stored_key]
        return None

    def get(self, key: str, default: Any = None) -> Any:
        value: Any = self[key]
        if value is None:
            return default
        return value

    def keys(self) -> Any:
        return list(self._values.keys())

    def items(self) -> Any:
        return list(self._values.items())

    def get_all(self, key: str, default: Any = None) -> Any:
        value: Any = self[key]
        if value is None:
            return default
        if isinstance(value, list):
            return value
        return [value]

    def __contains__(self, key: str) -> bool:
        return self[key] is not None


class Distribution:
    def __init__(self, name: Any = None, version: Any = None,
                 metadata_values: Any = None):
        self._name: Any = name
        self._version: Any = version
        values: Any = {}
        if metadata_values is not None:
            for key in metadata_values:
                values[key] = metadata_values[key]
        if name is not None and "Name" not in values:
            values["Name"] = name
        if version is not None and "Version" not in values:
            values["Version"] = version
        self._metadata: Any = _Metadata(values)

    @property
    def metadata(self) -> Any:
        return self._metadata

    @property
    def name(self) -> Any:
        if self._name is not None:
            return self._name
        return self._metadata["Name"]

    @property
    def version(self) -> Any:
        if self._version is not None:
            return self._version
        return self._metadata["Version"]

    @property
    def entry_points(self) -> Any:
        return EntryPoints()

    @property
    def files(self) -> Any:
        return None

    @property
    def requires(self) -> Any:
        return None

    def locate_file(self, path: Any) -> Any:
        return path

    def read_text(self, filename: str) -> Any:
        return None

    def __repr__(self) -> str:
        return ("<Distribution " + repr(self.name) + " " +
                repr(self.version) + ">")


def distribution(name: str) -> Any:
    raise PackageNotFoundError(name)


def distributions() -> Any:
    return iter([])


def version(name: str) -> str:
    raise PackageNotFoundError(name)


def metadata(name: str) -> Any:
    raise PackageNotFoundError(name)


def entry_points(**params: dict[str, Any]) -> Any:
    return EntryPoints().select(**params)


def files(name: str) -> Any:
    raise PackageNotFoundError(name)


def requires(name: str) -> Any:
    raise PackageNotFoundError(name)


def packages_distributions() -> Any:
    return {}
'''

_IMPORTLIB_RESOURCES = r'''
# importlib.resources subset (embedded pyaot shim, standalone
# only; under --ffi the real stdlib module is used).
#
# files() returns a filesystem-backed Traversable rooted at the
# anchor package directory when the compiled module has a real
# __file__/__path__ on disk (local packages).  Embedded shim
# modules and modules without a file raise ModuleNotFoundError /
# TypeError like a package without resources; nothing is faked.
import importlib
import os
from typing import Any


class _Traversable:
    def __init__(self, path: str):
        self._trav_path: str = path

    @property
    def name(self) -> str:
        return os.path.basename(self._trav_path.rstrip("/"))

    def joinpath(self, *descendants: list[Any]) -> Any:
        result = self._trav_path
        for descendant in descendants:
            result = os.path.join(result, str(descendant))
        return _Traversable(result)

    def __truediv__(self, descendant: Any) -> Any:
        return self.joinpath(descendant)

    def is_dir(self) -> bool:
        return os.path.isdir(self._trav_path)

    def is_file(self) -> bool:
        return os.path.isfile(self._trav_path)

    def iterdir(self) -> Any:
        for entry in os.listdir(self._trav_path):
            yield _Traversable(os.path.join(self._trav_path, entry))

    def read_bytes(self) -> bytes:
        with open(self._trav_path, "rb") as handle:
            return handle.read()

    def read_text(self, encoding: str = "utf-8",
                  errors: Any = None) -> str:
        with open(self._trav_path, "r") as handle:
            return handle.read()

    def open(self, mode: str = "r", *args: list[Any],
             **kwargs: dict[str, Any]) -> Any:
        return open(self._trav_path, mode)

    def __repr__(self) -> str:
        return repr(self._trav_path)

    def __str__(self) -> str:
        return self._trav_path


class _AsFile:
    def __init__(self, traversable: Any):
        self._traversable: Any = traversable

    def __enter__(self) -> Any:
        path: Any = getattr(self._traversable, "_trav_path", None)
        if path is None:
            raise TypeError(
                "as_file() requires a filesystem resource")
        import pathlib
        return pathlib.Path(path)

    def __exit__(self, exc_type: Any, exc_val: Any,
                 exc_tb: Any) -> bool:
        return False


def files(anchor: Any) -> Any:
    if isinstance(anchor, str):
        module: Any = importlib.import_module(anchor)
    else:
        module = anchor
    search: Any = getattr(module, "__path__", None)
    if search:
        for entry in search:
            return _Traversable(str(entry))
    origin: Any = getattr(module, "__file__", None)
    if origin:
        return _Traversable(os.path.dirname(str(origin)))
    raise TypeError(
        "Package has no location: " +
        repr(getattr(module, "__name__", anchor)))


def as_file(path: Any) -> Any:
    return _AsFile(path)


def read_text(anchor: Any, resource: str,
              encoding: str = "utf-8",
              errors: Any = None) -> str:
    return files(anchor).joinpath(resource).read_text(
        encoding=encoding)


def read_binary(anchor: Any, resource: str) -> bytes:
    return files(anchor).joinpath(resource).read_bytes()


def open_text(anchor: Any, resource: str,
              encoding: str = "utf-8",
              errors: Any = None) -> Any:
    return files(anchor).joinpath(resource).open("r")


def open_binary(anchor: Any, resource: str) -> Any:
    return files(anchor).joinpath(resource).open("rb")


def is_resource(anchor: Any, name: str) -> bool:
    return files(anchor).joinpath(name).is_file()


def contents(anchor: Any) -> Any:
    for entry in files(anchor).iterdir():
        yield entry.name
'''

_IMPORTLIB_ABC = r'''
# importlib.abc subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).  Base classes for
# isinstance/subclass checks; dynamic finders/loaders cannot be
# installed standalone (see importlib shim limits).
import os
from typing import Any


class Finder:
    def find_module(self, fullname: str,
                    path: Any = None) -> Any:
        return None


class MetaPathFinder(Finder):
    def find_spec(self, fullname: str, path: Any,
                  target: Any = None) -> Any:
        return None

    def invalidate_caches(self) -> None:
        return None


class PathEntryFinder(Finder):
    def find_spec(self, fullname: str,
                  target: Any = None) -> Any:
        return None

    def invalidate_caches(self) -> None:
        return None


class Loader:
    def create_module(self, spec: Any) -> Any:
        return None

    def exec_module(self, module: Any) -> None:
        raise NotImplementedError(
            "Loader.exec_module() is not implemented")

    def load_module(self, fullname: str) -> Any:
        raise ImportError(
            "load_module() is deprecated and unsupported")


class ResourceLoader(Loader):
    def get_data(self, path: str) -> bytes:
        raise OSError("get_data() is not implemented")


class InspectLoader(Loader):
    def is_package(self, fullname: str) -> bool:
        raise ImportError(
            "is_package() is not implemented")

    def get_code(self, fullname: str) -> Any:
        return None

    def get_source(self, fullname: str) -> Any:
        return None


class ExecutionLoader(InspectLoader):
    def get_filename(self, fullname: str) -> str:
        raise ImportError(
            "get_filename() is not implemented")


class SourceLoader(ExecutionLoader):
    def get_data(self, path: str) -> bytes:
        with open(path, "rb") as handle:
            return handle.read()

    def path_stats(self, path: str) -> Any:
        stat: Any = os.stat(path)
        return {"mtime": stat.st_mtime, "size": stat.st_size}
'''

_WEAKREF = r'''
# weakref subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# HONEST GC SEMANTICS: the pyaot native runtime is leak-mostly --
# it has no reference counting and no garbage collector, so
# objects are never freed during the program's life.  A weak
# reference therefore never dies: ref() always returns the
# referent, callbacks are never called for object death, and
# WeakKeyDictionary/WeakValueDictionary/WeakSet entries are never
# removed automatically.  This is memory-safe (nothing dangles)
# and functionally correct for caches keyed by long-lived objects
# (the common g4f pattern), but programs that rely on prompt
# collection for correctness will observe CPython-different
# behaviour.  finalize() callbacks DO run at process exit (via
# the atexit shim), matching CPython's exit behaviour for
# still-live objects.  Use --ffi for real weakref semantics.
import atexit
from typing import Any

__all__ = [
    "ref", "proxy", "CallableProxyType", "ProxyType",
    "ReferenceType", "WeakKeyDictionary", "WeakValueDictionary",
    "WeakSet", "finalize", "getweakrefcount", "getweakrefs",
    "ReferenceError",
]

class ReferenceType:
    """weakref.ref: callable returning the referent (never dead
    in the leak-mostly native runtime; see module notes)."""

    def __init__(self, obj: Any, callback: Any = None):
        self._obj: Any = obj
        self._callback: Any = callback
        self._hash: Any = None
        try:
            self._hash = hash(obj)
        except TypeError:
            self._hash = None

    def __call__(self) -> Any:
        return self._obj

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, ReferenceType):
            return self._obj is other._obj or self._obj == other._obj
        return NotImplemented

    def __ne__(self, other: Any) -> bool:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __hash__(self) -> int:
        if self._hash is not None:
            return self._hash
        return hash(self._obj)

    def __repr__(self) -> str:
        return "<weakref at " + hex(id(self)) + "; to " + \
            repr(type(self._obj).__name__) + " at " + \
            hex(id(self._obj)) + ">"


def ref(obj: Any, callback: Any = None) -> Any:
    return ReferenceType(obj, callback)


class ProxyType:
    """weakref.proxy: forwards attribute access, calls, and the
    common operators to the referent.  The referent never dies
    (see module notes), so ReferenceError is never raised."""

    def __init__(self, obj: Any, callback: Any = None):
        self.__dict__["_obj"] = obj
        self.__dict__["_callback"] = callback

    def _referent(self) -> Any:
        return self.__dict__["_obj"]

    def __getattr__(self, name: str) -> Any:
        return getattr(self._referent(), name)

    def __setattr__(self, name: str, value: Any) -> None:
        if name in ("_obj", "_callback"):
            self.__dict__[name] = value
        else:
            setattr(self._referent(), name, value)

    def __delattr__(self, name: str) -> None:
        delattr(self._referent(), name)

    def __call__(self, *args: list[Any],
                 **kwargs: dict[str, Any]) -> Any:
        return self._referent()(*args, **kwargs)

    def __repr__(self) -> str:
        referent = self._referent()
        return "<weakproxy at " + hex(id(self)) + " to " \
            + type(referent).__name__ + " at " \
            + hex(id(referent)) + ">"

    def __str__(self) -> str:
        return str(self._referent())

    def __bool__(self) -> bool:
        return bool(self._referent())

    def __len__(self) -> int:
        return len(self._referent())

    def __iter__(self) -> Any:
        return iter(self._referent())

    def __contains__(self, item: Any) -> bool:
        return item in self._referent()

    def __getitem__(self, key: Any) -> Any:
        return self._referent()[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._referent()[key] = value

    def __delitem__(self, key: Any) -> None:
        del self._referent()[key]

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, ProxyType):
            other = other._referent()
        return self._referent() == other

    def __ne__(self, other: Any) -> bool:
        if isinstance(other, ProxyType):
            other = other._referent()
        return self._referent() != other

    def __lt__(self, other: Any) -> bool:
        if isinstance(other, ProxyType):
            other = other._referent()
        return self._referent() < other

    def __le__(self, other: Any) -> bool:
        if isinstance(other, ProxyType):
            other = other._referent()
        return self._referent() <= other

    def __gt__(self, other: Any) -> bool:
        if isinstance(other, ProxyType):
            other = other._referent()
        return self._referent() > other

    def __ge__(self, other: Any) -> bool:
        if isinstance(other, ProxyType):
            other = other._referent()
        return self._referent() >= other

    def __hash__(self) -> int:
        return hash(self._referent())

    def __add__(self, other: Any) -> Any:
        return self._referent() + other

    def __radd__(self, other: Any) -> Any:
        return other + self._referent()

    def __sub__(self, other: Any) -> Any:
        return self._referent() - other

    def __rsub__(self, other: Any) -> Any:
        return other - self._referent()

    def __mul__(self, other: Any) -> Any:
        return self._referent() * other

    def __rmul__(self, other: Any) -> Any:
        return other * self._referent()


CallableProxyType = ProxyType


def proxy(obj: Any, callback: Any = None) -> Any:
    return ProxyType(obj, callback)


class WeakKeyDictionary:
    """Mapping keyed by objects; entries are never removed
    automatically (referents never die, see module notes)."""

    def __init__(self, dict: Any = None, **kwargs: dict[str, Any]):
        self._data: Any = {}
        if dict is not None:
            self.update(dict)
        if kwargs:
            self.update(kwargs)

    def __getitem__(self, key: Any) -> Any:
        return self._data[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._data[key] = value

    def __delitem__(self, key: Any) -> None:
        del self._data[key]

    def __contains__(self, key: Any) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data.keys())

    def __repr__(self) -> str:
        return repr(self._data)

    def get(self, key: Any, default: Any = None) -> Any:
        return self._data.get(key, default)

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self._data:
            return self._data.pop(key)
        return default

    def popitem(self) -> Any:
        return self._data.popitem()

    def setdefault(self, key: Any, default: Any = None) -> Any:
        return self._data.setdefault(key, default)

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self._data[key] = other[key]
            else:
                for key, value in other:
                    self._data[key] = value
        for key in kwargs:
            self._data[key] = kwargs[key]

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return WeakKeyDictionary(self._data)

    def keys(self) -> Any:
        return list(self._data.keys())

    def values(self) -> Any:
        return list(self._data.values())

    def items(self) -> Any:
        return list(self._data.items())

    def keyrefs(self) -> Any:
        return [ref(key) for key in self._data.keys()]


class WeakValueDictionary:
    """Mapping with object values; entries are never removed
    automatically (referents never die, see module notes)."""

    def __init__(self, dict: Any = None, **kwargs: dict[str, Any]):
        self._data: Any = {}
        if dict is not None:
            self.update(dict)
        if kwargs:
            self.update(kwargs)

    def __getitem__(self, key: Any) -> Any:
        return self._data[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._data[key] = value

    def __delitem__(self, key: Any) -> None:
        del self._data[key]

    def __contains__(self, key: Any) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data.keys())

    def __repr__(self) -> str:
        return repr(self._data)

    def get(self, key: Any, default: Any = None) -> Any:
        return self._data.get(key, default)

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self._data:
            return self._data.pop(key)
        return default

    def popitem(self) -> Any:
        return self._data.popitem()

    def setdefault(self, key: Any, default: Any = None) -> Any:
        return self._data.setdefault(key, default)

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self._data[key] = other[key]
            else:
                for key, value in other:
                    self._data[key] = value
        for key in kwargs:
            self._data[key] = kwargs[key]

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return WeakValueDictionary(self._data)

    def keys(self) -> Any:
        return list(self._data.keys())

    def values(self) -> Any:
        return list(self._data.values())

    def items(self) -> Any:
        return list(self._data.items())

    def valuerefs(self) -> Any:
        return [(key, ref(value))
                for key, value in self._data.items()]


class WeakSet:
    """Set of objects; entries are never removed automatically
    (referents never die, see module notes)."""

    def __init__(self, data: Any = None):
        self._data: Any = set()
        if data is not None:
            for item in data:
                self._data.add(item)

    def add(self, item: Any) -> None:
        self._data.add(item)

    def discard(self, item: Any) -> None:
        self._data.discard(item)

    def remove(self, item: Any) -> None:
        self._data.remove(item)

    def pop(self) -> Any:
        return self._data.pop()

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return WeakSet(self._data)

    def __contains__(self, item: Any) -> bool:
        return item in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data)

    def __repr__(self) -> str:
        if not self._data:
            return "WeakSet()"
        return "WeakSet(" + repr(self._data) + ")"

    def union(self, other: Any) -> Any:
        return WeakSet(self._data.union(set(other)))

    def intersection(self, other: Any) -> Any:
        return WeakSet(self._data.intersection(set(other)))

    def difference(self, other: Any) -> Any:
        return WeakSet(self._data.difference(set(other)))

    def issubset(self, other: Any) -> bool:
        return self._data.issubset(set(other))

    def issuperset(self, other: Any) -> bool:
        return self._data.issuperset(set(other))


_finalizers: Any = []


class finalize:
    """finalize(obj, func, *args, **kwargs): func runs at process
    exit (the object never dies earlier; see module notes), or
    when detach()/__call__() is invoked explicitly."""

    def __init__(self, obj: Any, func: Any,
                 *args: list[Any], **kwargs: dict[str, Any]):
        self._obj: Any = obj
        self._func: Any = func
        self._args: Any = tuple(args)
        self._kwargs: Any = dict(kwargs)
        self._alive = True
        self.atexit = True
        _finalizers.append(self)
        atexit.register(self._run_at_exit)

    @property
    def alive(self) -> bool:
        return self._alive

    def detach(self) -> Any:
        if not self._alive:
            return None
        self._alive = False
        return (self._obj, self._func, self._args, self._kwargs)

    def __call__(self) -> Any:
        if not self._alive:
            return None
        self._alive = False
        return self._func(*self._args, **self._kwargs)

    def _run_at_exit(self) -> None:
        if self._alive and self.atexit:
            self.__call__()

    @staticmethod
    def _exitfunc() -> None:
        for fin in list(_finalizers):
            fin._run_at_exit()


def getweakrefcount(obj: Any) -> int:
    # Weak references are not tracked (see module notes).
    return 0


def getweakrefs(obj: Any) -> Any:
    return []
'''

_WEBBROWSER = r'''
# webbrowser subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# open()/open_new()/open_new_tab() launch a real browser/opener
# via the subprocess shim: $BROWSER (colon-separated command
# list, %s placeholder like CPython), else xdg-open, else
# sensible-browser/www-browser, else macOS `open`.  Background
# launch (Popen, not waited on), matching CPython returning True
# once the opener started.  Returns False when no opener exists.
# Limits: no per-browser controller classes beyond a generic
# BackgroundBrowser/GenericBrowser; register() stores custom
# controllers and get() returns them.
import os
import shutil
import subprocess
from typing import Any

__all__ = ["Error", "open", "open_new", "open_new_tab", "get",
           "register", "BackgroundBrowser", "GenericBrowser"]


class Error(Exception):
    pass


class BackgroundBrowser:
    """Controller running a command in the background."""

    def __init__(self, name: str = ""):
        self.name = name
        self.args: Any = []

    def open(self, url: str, new: int = 0,
             autoraise: bool = True) -> bool:
        cmd: Any = [self.name]
        replaced = False
        for arg in self.args:
            if "%s" in arg:
                cmd.append(arg.replace("%s", url))
                replaced = True
            else:
                cmd.append(arg)
        if not replaced:
            cmd.append(url)
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except OSError:
            return False
        return True

    def open_new(self, url: str) -> bool:
        return self.open(url, 1)

    def open_new_tab(self, url: str) -> bool:
        return self.open(url, 2)


GenericBrowser = BackgroundBrowser

_browsers: Any = {}
_tryorder: Any = []
_registered = False


def register(name: str, klass: Any, instance: Any = None,
             *, preferred: bool = False) -> None:
    if instance is None:
        instance = klass(name)
    _browsers[name.lower()] = instance
    if preferred:
        _tryorder.insert(0, name.lower())
    else:
        _tryorder.append(name.lower())


def _register_defaults() -> None:
    global _registered
    if _registered:
        return None
    _registered = True
    browser_env = os.environ.get("BROWSER", "")
    if browser_env:
        for entry in browser_env.split(os.pathsep):
            entry = entry.strip()
            if not entry:
                continue
            parts = entry.split()
            controller = BackgroundBrowser(parts[0])
            controller.args = parts[1:]
            _browsers[parts[0].lower()] = controller
            _tryorder.append(parts[0].lower())
        return None
    for candidate in ("xdg-open", "sensible-browser",
                      "www-browser", "open"):
        path = shutil.which(candidate)
        if path:
            controller = BackgroundBrowser(path)
            _browsers[candidate] = controller
            _tryorder.append(candidate)


def get(using: str = None) -> Any:
    _register_defaults()
    if using is not None:
        key = using.lower()
        if key in _browsers:
            return _browsers[key]
        path = shutil.which(using)
        if path:
            return BackgroundBrowser(path)
        raise Error("could not locate runnable browser")
    for name in _tryorder:
        return _browsers[name]
    raise Error("could not locate runnable browser")


def open(url: str, new: int = 0, autoraise: bool = True) -> bool:
    _register_defaults()
    for name in _tryorder:
        if _browsers[name].open(url, new, autoraise):
            return True
    return False


def open_new(url: str) -> bool:
    return open(url, 1)


def open_new_tab(url: str) -> bool:
    return open(url, 2)
'''

_HMAC = r'''
# hmac subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  RFC 2104 HMAC over the
# hashlib shim; compare_digest is constant-time for equal-length
# inputs.  Implemented over one-shot digest bytes (no hash-object
# factories) for the native runtime.
import hashlib
from typing import Any

__all__ = ["new", "HMAC", "digest", "compare_digest",
           "digest_size", "block_size"]

digest_size = None
block_size = 64


def _digest_bytes(name: str, data: bytes) -> bytes:
    if name == "md5":
        return hashlib.md5(data).digest()
    if name == "sha1":
        return hashlib.sha1(data).digest()
    if name == "sha224":
        return hashlib.sha224(data).digest()
    if name == "sha256":
        return hashlib.sha256(data).digest()
    if name == "sha384":
        return hashlib.sha384(data).digest()
    if name == "sha512":
        return hashlib.sha512(data).digest()
    raise ValueError("unsupported digestmod: " + name)


def _digest_name(digestmod: Any) -> str:
    if isinstance(digestmod, str):
        name = digestmod.lower().replace("-", "").replace("_", "")
        if name in ("md5", "sha1", "sha224", "sha256", "sha384",
                    "sha512"):
            return name
        raise ValueError("unsupported digestmod: " + digestmod)
    func_name = getattr(digestmod, "__name__", "")
    if func_name in ("md5", "sha1", "sha224", "sha256", "sha384",
                     "sha512"):
        return func_name
    raise TypeError(
        "digestmod: expected a string or hashlib constructor")


def _block_size(name: str) -> int:
    if name in ("sha384", "sha512"):
        return 128
    return 64


def _digest_size(name: str) -> int:
    if name == "md5":
        return 16
    if name == "sha1":
        return 20
    if name == "sha224":
        return 28
    if name == "sha256":
        return 32
    if name == "sha384":
        return 48
    return 64


class HMAC:
    def __init__(self, key: Any, msg: Any = None,
                 digestmod: Any = ""):
        if not isinstance(key, (bytes, bytearray)):
            raise TypeError(
                "key: expected bytes or bytearray, but got "
                + repr(type(key).__name__))
        if not digestmod:
            raise TypeError(
                "Missing required parameter 'digestmod'.")
        self._name: str = _digest_name(digestmod)
        self.block_size: int = _block_size(self._name)
        self.digest_size: int = _digest_size(self._name)
        self.name: str = "hmac-" + self._name
        key_bytes = bytes(key)
        if len(key_bytes) > self.block_size:
            key_bytes = _digest_bytes(self._name, key_bytes)
        key_bytes = key_bytes + b"\x00" * (
            self.block_size - len(key_bytes))
        ipad = bytearray()
        opad = bytearray()
        for byte in key_bytes:
            ipad.append(byte ^ 0x36)
            opad.append(byte ^ 0x5C)
        self._ipad: bytes = bytes(ipad)
        self._opad: bytes = bytes(opad)
        self._data = bytearray()
        if msg is not None:
            self.update(msg)

    def update(self, msg: Any) -> None:
        if isinstance(msg, str):
            raise TypeError("Strings must be encoded before hashing")
        self._data += bytes(msg)

    def digest(self) -> bytes:
        inner = _digest_bytes(self._name,
                              self._ipad + bytes(self._data))
        return _digest_bytes(self._name, self._opad + inner)

    def hexdigest(self) -> str:
        digits = "0123456789abcdef"
        result = ""
        for byte in self.digest():
            result += digits[byte // 16] + digits[byte % 16]
        return result

    def copy(self) -> Any:
        other = HMAC(b"", None, self._name)
        other._ipad = self._ipad
        other._opad = self._opad
        other._data = bytearray(self._data)
        return other


def new(key: Any, msg: Any = None, digestmod: Any = "") -> Any:
    return HMAC(key, msg, digestmod)


def digest(key: Any, msg: Any, digestmod: Any) -> bytes:
    return HMAC(key, msg, digestmod).digest()


def compare_digest(a: Any, b: Any) -> bool:
    if isinstance(a, str) and isinstance(b, str):
        a_bytes = a.encode("ascii")
        b_bytes = b.encode("ascii")
    elif isinstance(a, (bytes, bytearray)) and \
            isinstance(b, (bytes, bytearray)):
        a_bytes = bytes(a)
        b_bytes = bytes(b)
    else:
        raise TypeError(
            "unsupported operand types(s) or combination of types: "
            + repr(type(a).__name__) + " and "
            + repr(type(b).__name__))
    if len(a_bytes) != len(b_bytes):
        return False
    result = 0
    for index in range(len(a_bytes)):
        result |= a_bytes[index] ^ b_bytes[index]
    return result == 0


'''

_SHLEX = r'''
# shlex subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  POSIX shell lexing:
# split/quote/join with CPython-compatible quoting, plus a
# shlex class with punctuation_chars/comments support basics.
import os
import re
from typing import Any

__all__ = ["split", "join", "quote", "shlex"]

_SAFE_RE = re.compile(r"^[a-zA-Z0-9_@%+=:,./-]+$")


def quote(s: str) -> str:
    if not s:
        return "''"
    if _SAFE_RE.match(s) is not None:
        return s
    return "'" + s.replace("'", "'\"'\"'") + "'"


def join(split_command: Any) -> str:
    return " ".join(quote(arg) for arg in split_command)


def split(s: str, comments: bool = False,
          posix: bool = True) -> Any:
    lex = shlex(s, posix=posix)
    lex.whitespace_split = True
    if not comments:
        lex.commenters = ""
    return list(lex)


class shlex:
    def __init__(self, instream: Any = None, infile: str = None,
                 posix: bool = False,
                 punctuation_chars: Any = False):
        if instream is None:
            instream = ""
        if isinstance(instream, str):
            self.instream: Any = instream
        else:
            self.instream = instream.read()
        self.infile = infile
        self.posix = posix
        self.eof: Any = "" if posix else None
        self.commenters = "#"
        self.wordchars = (
            "abcdfeghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "0123456789_")
        self.whitespace = " \t\r\n"
        self.whitespace_split = False
        self.quotes = "\"'"
        self.escape = "\\"
        self.escapedquotes = "\""
        self.state: Any = " "
        self.token: Any = ""
        self._pos = 0
        self.lineno = 1
        self.debug = 0
        if punctuation_chars:
            if punctuation_chars is True:
                self.punctuation_chars = "();<>|&"
            else:
                self.punctuation_chars = punctuation_chars
            self.wordchars = self.wordchars + "~-./?*=:"
        else:
            self.punctuation_chars = ""

    def __iter__(self):
        return self

    def __next__(self) -> str:
        token = self.get_token()
        if token == self.eof:
            raise StopIteration
        return token

    def get_token(self) -> Any:
        while True:
            if self._pos >= len(self.instream):
                if self.state == " ":
                    return self.eof
                if self.state in self.quotes:
                    raise ValueError("No closing quotation")
                if self.state == self.escape:
                    raise ValueError("No escaped character")
                token = self.token
                self.token = ""
                self.state = " "
                return token
            nextchar = self.instream[self._pos]
            self._pos += 1
            if nextchar == "\n":
                self.lineno += 1
            if self.state is None:
                self.token = ""
                if not nextchar:
                    self.state = " "
                    return self.eof
                elif nextchar in self.whitespace:
                    if self.debug >= 2:
                        pass
                elif nextchar in self.commenters:
                    self._skip_comment()
                elif self.posix and nextchar in self.escape:
                    self.state = self.escape
                elif nextchar in self.wordchars:
                    self.token = nextchar
                    self.state = "a"
                elif nextchar in self.punctuation_chars:
                    self.token = nextchar
                    self.state = "c"
                elif nextchar in self.quotes:
                    if not self.posix:
                        self.token = nextchar
                    self.state = nextchar
                elif self.whitespace_split:
                    self.token = nextchar
                    self.state = "a"
                else:
                    self.token = nextchar
                    self.state = " "
                    return self.token
            elif self.state == " ":
                self.token = ""
                if not nextchar:
                    self.state = " "
                    return self.eof
                elif nextchar in self.whitespace:
                    pass
                elif nextchar in self.commenters:
                    self._skip_comment()
                elif self.posix and nextchar in self.escape:
                    self.state = self.escape
                elif nextchar in self.wordchars:
                    self.token = nextchar
                    self.state = "a"
                elif nextchar in self.punctuation_chars:
                    self.token = nextchar
                    self.state = "c"
                elif nextchar in self.quotes:
                    if not self.posix:
                        self.token = nextchar
                    self.state = nextchar
                elif self.whitespace_split:
                    self.token = nextchar
                    self.state = "a"
                else:
                    self.token = nextchar
                    self.state = " "
                    return self.token
            elif self.state in self.quotes:
                if not nextchar:
                    raise ValueError("No closing quotation")
                if nextchar == self.state:
                    if not self.posix:
                        self.token = self.token + nextchar
                        self.state = " "
                        return self.token
                    else:
                        self.state = "a"
                elif self.posix and nextchar in self.escape and \
                        self.state in self.escapedquotes:
                    self.state = self.escape
                else:
                    self.token = self.token + nextchar
            elif self.state == self.escape:
                if not nextchar:
                    raise ValueError("No escaped character")
                if self.token or not self.whitespace_split:
                    self.token = self.token + nextchar
                self.state = "a"
            elif self.state in ("a", "c"):
                if not nextchar:
                    self.state = " "
                    return self.token
                elif nextchar in self.whitespace:
                    if self.debug >= 2:
                        pass
                    self.state = " "
                    if self.token or (self.posix and
                                       self.state in self.quotes):
                        return self.token
                elif nextchar in self.commenters:
                    self._skip_comment()
                    if self.posix:
                        self.state = " "
                        if self.token:
                            return self.token
                elif self.state == "c":
                    if nextchar in self.punctuation_chars:
                        self.token = self.token + nextchar
                    else:
                        self._pos -= 1
                        if nextchar == "\n":
                            self.lineno -= 1
                        self.state = " "
                        return self.token
                elif self.posix and nextchar in self.quotes:
                    self.state = nextchar
                elif self.posix and nextchar in self.escape:
                    self.state = self.escape
                elif nextchar in self.wordchars or \
                        nextchar in self.punctuation_chars or \
                        self.whitespace_split:
                    self.token = self.token + nextchar
                else:
                    if self.punctuation_chars:
                        self._pos -= 1
                        if nextchar == "\n":
                            self.lineno -= 1
                    self.state = " "
                    if self.token:
                        return self.token

    def _skip_comment(self) -> None:
        while self._pos < len(self.instream):
            ch = self.instream[self._pos]
            self._pos += 1
            if ch == "\n":
                self.lineno += 1
                break

    def push_token(self, tok: str) -> None:
        # Simplified: re-lex the pushed token first.
        self.instream = tok + " " + self.instream[self._pos:]
        self._pos = 0
'''

_TRACEBACK = r'''
# traceback subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Limits: compiled programs carry no Python frame stack, so no
# file/line frames can be shown.  format_exc()/print_exc() render
# the current exception as "TypeName: message" (the same
# documented subset the logging shim uses for exc_info), and
# format_exception() does the same for an explicit exception.
# extract_tb()/format_tb() return empty lists.  This is honest
# degradation, not a fabricated traceback.
import sys
from typing import Any

__all__ = [
    "format_exc", "print_exc", "format_exception",
    "print_exception", "format_exception_only", "extract_tb",
    "format_tb", "print_tb", "extract_stack", "format_stack",
    "print_stack", "StackSummary", "TracebackException",
]


def _render(name: str, message: str) -> str:
    if name == "None" or name == "NoneType":
        return "NoneType: None\n"
    if message:
        return name + ": " + message + "\n"
    return name + "\n"


def format_exc(limit: Any = None, chain: bool = True) -> str:
    info: Any = sys.exc_info()
    return _render(info[0], info[1])


def print_exc(limit: Any = None, file: Any = None,
              chain: bool = True) -> None:
    text = format_exc(limit, chain)
    if file is None:
        sys.stderr.write(text)
    else:
        file.write(text)


def format_exception_only(exc: Any = None, *,
                          _compact: bool = False) -> Any:
    if exc is None:
        info: Any = sys.exc_info()
        return [_render(info[0], info[1])]
    return [_render(type(exc).__name__, str(exc))]


def format_exception(exc: Any = None, /, value: Any = None,
                     tb: Any = None, limit: Any = None,
                     chain: bool = True, **kwargs: dict[str, Any]) -> Any:
    # Accept both format_exception(exc) and the legacy
    # format_exception(etype, value, tb) call shapes.
    if value is not None:
        name = getattr(exc, "__name__", str(exc))
        return [_render(name, str(value))]
    if exc is None:
        info: Any = sys.exc_info()
        return [_render(info[0], info[1])]
    return [_render(type(exc).__name__, str(exc))]


def print_exception(exc: Any = None, /, value: Any = None,
                    tb: Any = None, limit: Any = None,
                    file: Any = None, chain: bool = True,
                    **kwargs: dict[str, Any]) -> None:
    text = "".join(format_exception(exc, value, tb, limit, chain))
    if file is None:
        sys.stderr.write(text)
    else:
        file.write(text)


def extract_tb(tb: Any = None, limit: Any = None) -> Any:
    return []


def format_tb(tb: Any = None, limit: Any = None) -> Any:
    return []


def print_tb(tb: Any = None, limit: Any = None,
             file: Any = None) -> None:
    return None


def extract_stack(f: Any = None, limit: Any = None) -> Any:
    return []


def format_stack(f: Any = None, limit: Any = None) -> Any:
    return []


def print_stack(f: Any = None, limit: Any = None,
                file: Any = None) -> None:
    return None


class StackSummary:
    @staticmethod
    def extract(frame_gen: Any, *,
                capture_locals: bool = False) -> Any:
        return StackSummary()

    @staticmethod
    def from_list(a_list: Any) -> Any:
        return StackSummary()

    def format(self) -> Any:
        return []

    def __iter__(self) -> Any:
        return iter([])

    def __len__(self) -> int:
        return 0


class TracebackException:
    def __init__(self, exc_type: Any, exc_value: Any, exc_tb: Any,
                 *, limit: Any = None, lookup_lines: bool = True,
                 capture_locals: bool = False, compact: bool = False,
                 max_group_width: int = 15,
                 max_group_depth: int = 10):
        self.exc_type: Any = exc_type
        self._exc_value: Any = exc_value
        name = getattr(exc_type, "__name__", str(exc_type))
        self._text = _render(name, str(exc_value))

    @classmethod
    def from_exception(cls, exc: Any, **kwargs: dict[str, Any]) -> Any:
        return cls(type(exc), exc, None)

    def format(self, *, chain: bool = True) -> Any:
        return [self._text]

    def format_exception_only(self) -> Any:
        return [self._text]
'''

_COLLECTIONS = r'''
# collections subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# OrderedDict (insertion-ordered, move_to_end, popitem(last)),
# defaultdict, Counter, deque, ChainMap, UserDict/UserList/
# UserString, namedtuple.  Limits: namedtuple classes are built
# dynamically over a tuple subclass; _fields/_asdict/_replace/
# _make work, pickle support does not.  deque maxlen is honored;
# deque rotate/index/count/remove work.
from typing import Any

__all__ = [
    "OrderedDict", "defaultdict", "Counter", "deque", "ChainMap",
    "UserDict", "UserList", "UserString", "namedtuple",
]


class OrderedDict:
    def __init__(self, *args: Any,
                 **kwargs: dict[str, Any]):
        self._data: Any = {}
        if args:
            self.update(args[0])
        if kwargs:
            self.update(kwargs)

    def __getitem__(self, key: Any) -> Any:
        return self._data[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._data[key] = value

    def __delitem__(self, key: Any) -> None:
        del self._data[key]

    def __contains__(self, key: Any) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data.keys())

    def __reversed__(self) -> Any:
        return iter(list(reversed(list(self._data.keys()))))

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, OrderedDict):
            return list(self._data.items()) == \
                list(other._data.items())
        if isinstance(other, dict):
            return self._data == other
        return NotImplemented

    def __ne__(self, other: Any) -> bool:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def __repr__(self) -> str:
        if not self._data:
            return "OrderedDict()"
        parts: Any = []
        for k in self._data:
            parts.append(repr(k) + ": " + repr(self._data[k]))
        return "OrderedDict({" + ", ".join(parts) + "})"

    def get(self, key: Any, default: Any = None) -> Any:
        return self._data.get(key, default)

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self._data:
            return self._data.pop(key)
        if default is not None:
            return default
        raise KeyError(key)

    def popitem(self, last: bool = True) -> Any:
        if not self._data:
            raise KeyError("dictionary is empty")
        keys = list(self._data.keys())
        key = keys[-1] if last else keys[0]
        return (key, self._data.pop(key))

    def move_to_end(self, key: Any, last: bool = True) -> None:
        if key not in self._data:
            raise KeyError(key)
        value = self._data.pop(key)
        if last:
            self._data[key] = value
        else:
            rebuilt: Any = {key: value}
            for k in self._data:
                rebuilt[k] = self._data[k]
            self._data = rebuilt

    def setdefault(self, key: Any, default: Any = None) -> Any:
        return self._data.setdefault(key, default)

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self._data[key] = other[key]
            else:
                for pair in other:
                    self._data[pair[0]] = pair[1]
        for key in kwargs:
            self._data[key] = kwargs[key]

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return OrderedDict(self._data)

    def keys(self) -> Any:
        return list(self._data.keys())

    def values(self) -> Any:
        return list(self._data.values())

    def items(self) -> Any:
        return list(self._data.items())

    def __or__(self, other: Any) -> Any:
        result = OrderedDict(self._data)
        result.update(other)
        return result

    def __ior__(self, other: Any) -> Any:
        self.update(other)
        return self


class defaultdict:
    def __init__(self, default_factory: Any = None,
                 *args: Any, **kwargs: dict[str, Any]):
        if default_factory is not None and \
                not callable(default_factory):
            raise TypeError("first argument must be callable or None")
        self.default_factory: Any = default_factory
        self._data: Any = {}
        if args:
            self.update(args[0])
        if kwargs:
            self.update(kwargs)

    def __missing__(self, key: Any) -> Any:
        if self.default_factory is None:
            raise KeyError(key)
        value = self.default_factory()
        self._data[key] = value
        return value

    def __getitem__(self, key: Any) -> Any:
        if key not in self._data:
            return self.__missing__(key)
        return self._data[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self._data[key] = value

    def __delitem__(self, key: Any) -> None:
        del self._data[key]

    def __contains__(self, key: Any) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data.keys())

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, defaultdict):
            return self._data == other._data
        if isinstance(other, dict):
            return self._data == other
        return NotImplemented

    def __repr__(self) -> str:
        return "defaultdict(" + repr(self.default_factory) + ", " \
            + repr(self._data) + ")"

    def get(self, key: Any, default: Any = None) -> Any:
        return self._data.get(key, default)

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self._data:
            return self._data.pop(key)
        return default

    def popitem(self) -> Any:
        return self._data.popitem()

    def setdefault(self, key: Any, default: Any = None) -> Any:
        return self._data.setdefault(key, default)

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self._data[key] = other[key]
            else:
                for pair in other:
                    self._data[pair[0]] = pair[1]
        for key in kwargs:
            self._data[key] = kwargs[key]

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return defaultdict(self.default_factory, self._data)

    def keys(self) -> Any:
        return list(self._data.keys())

    def values(self) -> Any:
        return list(self._data.values())

    def items(self) -> Any:
        return list(self._data.items())


class Counter:
    def __init__(self, iterable: Any = None,
                 **kwargs: dict[str, Any]):
        self._data: Any = {}
        if iterable is not None:
            self.update(iterable)
        if kwargs:
            self.update(kwargs)

    def __getitem__(self, key: Any) -> int:
        return self._data.get(key, 0)

    def __setitem__(self, key: Any, value: int) -> None:
        self._data[key] = value

    def __delitem__(self, key: Any) -> None:
        if key in self._data:
            del self._data[key]

    def __contains__(self, key: Any) -> bool:
        return key in self._data

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data.keys())

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Counter):
            keys = set(self._data.keys())
            keys.update(other._data.keys())
            for key in keys:
                if self[key] != other[key]:
                    return False
            return True
        if isinstance(other, dict):
            return self._data == other
        return NotImplemented

    def __repr__(self) -> str:
        if not self._data:
            return "Counter()"
        items = ", ".join(
            repr(k) + ": " + repr(v)
            for k, v in self.most_common())
        return "Counter({" + items + "})"

    def get(self, key: Any, default: Any = None) -> Any:
        return self._data.get(key, default)

    def update(self, iterable: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if iterable is not None:
            if hasattr(iterable, "items"):
                for key in iterable:
                    self._data[key] = self._data.get(key, 0) \
                        + iterable[key]
            else:
                for key in iterable:
                    self._data[key] = self._data.get(key, 0) + 1
        for key in kwargs:
            self._data[key] = self._data.get(key, 0) + kwargs[key]

    def subtract(self, iterable: Any = None,
                 **kwargs: dict[str, Any]) -> None:
        if iterable is not None:
            if hasattr(iterable, "items"):
                for key in iterable:
                    self._data[key] = self._data.get(key, 0) \
                        - iterable[key]
            else:
                for key in iterable:
                    self._data[key] = self._data.get(key, 0) - 1
        for key in kwargs:
            self._data[key] = self._data.get(key, 0) - kwargs[key]

    def most_common(self, n: Any = None) -> Any:
        pairs = sorted(self._data.items(),
                       key=lambda kv: kv[1], reverse=True)
        if n is None:
            return pairs
        return pairs[:n]

    def elements(self) -> Any:
        result: Any = []
        for key in self._data:
            for _ in range(self._data[key]):
                result.append(key)
        return iter(result)

    def total(self) -> int:
        return sum(self._data.values())

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return Counter(self._data)

    def keys(self) -> Any:
        return list(self._data.keys())

    def values(self) -> Any:
        return list(self._data.values())

    def items(self) -> Any:
        return list(self._data.items())

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self._data:
            return self._data.pop(key)
        return default

    def setdefault(self, key: Any, default: Any = None) -> Any:
        return self._data.setdefault(key, default)

    def _combine(self, other: Any, op: str) -> Any:
        result = Counter()
        keys: Any = list(self._data.keys())
        if isinstance(other, Counter):
            for key in other._data:
                if key not in keys:
                    keys.append(key)
            for key in keys:
                if op == "add":
                    value = self[key] + other[key]
                elif op == "sub":
                    value = self[key] - other[key]
                elif op == "and":
                    value = min(self[key], other[key])
                else:
                    value = max(self[key], other[key])
                if value > 0:
                    result[key] = value
            return result
        return NotImplemented

    def __add__(self, other: Any) -> Any:
        return self._combine(other, "add")

    def __sub__(self, other: Any) -> Any:
        return self._combine(other, "sub")

    def __and__(self, other: Any) -> Any:
        return self._combine(other, "and")

    def __or__(self, other: Any) -> Any:
        return self._combine(other, "or")

    def __neg__(self) -> Any:
        result = Counter()
        for key in self._data:
            if self._data[key] < 0:
                result[key] = -self._data[key]
        return result

    def __pos__(self) -> Any:
        result = Counter()
        for key in self._data:
            if self._data[key] > 0:
                result[key] = self._data[key]
        return result


class deque:
    def __init__(self, iterable: Any = None,
                 maxlen: Any = None):
        if maxlen is not None and maxlen < 0:
            raise ValueError("maxlen must be non-negative")
        self.maxlen: Any = maxlen
        self._data: Any = []
        if iterable is not None:
            self.extend(iterable)

    def _trim(self) -> None:
        if self.maxlen is not None:
            while len(self._data) > self.maxlen:
                self._data.pop(0)

    def append(self, item: Any) -> None:
        if self.maxlen == 0:
            return None
        self._data.append(item)
        self._trim()

    def appendleft(self, item: Any) -> None:
        if self.maxlen == 0:
            return None
        self._data.insert(0, item)
        if self.maxlen is not None:
            while len(self._data) > self.maxlen:
                self._data.pop()

    def extend(self, iterable: Any) -> None:
        for item in iterable:
            self.append(item)

    def extendleft(self, iterable: Any) -> None:
        for item in iterable:
            self.appendleft(item)

    def pop(self) -> Any:
        if not self._data:
            raise IndexError("pop from an empty deque")
        return self._data.pop()

    def popleft(self) -> Any:
        if not self._data:
            raise IndexError("pop from an empty deque")
        return self._data.pop(0)

    def rotate(self, n: int = 1) -> None:
        if not self._data:
            return None
        n = n % len(self._data)
        if n:
            self._data = self._data[-n:] + self._data[:-n]

    def clear(self) -> None:
        self._data.clear()

    def copy(self) -> Any:
        return deque(self._data, self.maxlen)

    def count(self, item: Any) -> int:
        return self._data.count(item)

    def index(self, item: Any, start: int = 0,
              stop: Any = None) -> int:
        if stop is None:
            return self._data.index(item, start)
        return self._data.index(item, start, stop)

    def insert(self, index: int, item: Any) -> None:
        if self.maxlen is not None and \
                len(self._data) >= self.maxlen:
            raise IndexError("deque already at its maximum size")
        self._data.insert(index, item)

    def remove(self, item: Any) -> None:
        self._data.remove(item)

    def reverse(self) -> None:
        self._data.reverse()

    def __len__(self) -> int:
        return len(self._data)

    def __iter__(self):
        return list(self._data)

    def __reversed__(self) -> Any:
        return iter(list(reversed(self._data)))

    def __contains__(self, item: Any) -> bool:
        return item in self._data

    def __getitem__(self, index: Any) -> Any:
        if type(index).__name__ == "slice":
            return deque(self._data[index])
        return self._data[index]

    def __setitem__(self, index: int, value: Any) -> None:
        self._data[index] = value

    def __delitem__(self, index: Any) -> None:
        del self._data[index]

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, deque):
            return self._data == other._data
        return NotImplemented

    def __repr__(self) -> str:
        if self.maxlen is not None:
            return "deque(" + repr(self._data) + ", maxlen=" + \
                repr(self.maxlen) + ")"
        return "deque(" + repr(self._data) + ")"

    def __add__(self, other: Any) -> Any:
        if not isinstance(other, deque):
            return NotImplemented
        return deque(self._data + other._data, self.maxlen)

    def __mul__(self, n: int) -> Any:
        return deque(self._data * n, self.maxlen)

    def __rmul__(self, n: int) -> Any:
        return self.__mul__(n)

    def __bool__(self) -> bool:
        return bool(self._data)


class ChainMap:
    def __init__(self, *maps: list[Any]):
        self.maps: Any = list(maps) if maps else [{}]

    def __getitem__(self, key: Any) -> Any:
        for mapping in self.maps:
            if key in mapping:
                return mapping[key]
        return self.__missing__(key)

    def __missing__(self, key: Any) -> Any:
        raise KeyError(key)

    def __setitem__(self, key: Any, value: Any) -> None:
        self.maps[0][key] = value

    def __delitem__(self, key: Any) -> None:
        if key in self.maps[0]:
            del self.maps[0][key]
        else:
            raise KeyError(
                "Key not found in the first mapping: "
                + repr(key))

    def __contains__(self, key: Any) -> bool:
        for mapping in self.maps:
            if key in mapping:
                return True
        return False

    def __len__(self) -> int:
        return len(set().union(
            *[set(m.keys()) for m in self.maps]))

    def __iter__(self):
        seen: Any = set()
        result: Any = []
        for mapping in reversed(self.maps):
            for key in mapping:
                if key not in seen:
                    seen.add(key)
                    result.append(key)
        return iter(result)

    def __repr__(self) -> str:
        return "ChainMap(" + ", ".join(
            repr(m) for m in self.maps) + ")"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, ChainMap):
            return dict(self.items()) == dict(other.items())
        if isinstance(other, dict):
            return dict(self.items()) == other
        return NotImplemented

    def __bool__(self) -> bool:
        return any(bool(m) for m in self.maps)

    def get(self, key: Any, default: Any = None) -> Any:
        for mapping in self.maps:
            if key in mapping:
                return mapping[key]
        return default

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self.maps[0]:
            return self.maps[0].pop(key)
        return default

    def popitem(self) -> Any:
        return self.maps[0].popitem()

    def clear(self) -> None:
        self.maps[0].clear()

    def setdefault(self, key: Any, default: Any = None) -> Any:
        if key not in self:
            self.maps[0][key] = default
        return self[key]

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        self.maps[0].update(other if other is not None else {},
                            **kwargs)

    def keys(self) -> Any:
        return list(self.__iter__())

    def values(self) -> Any:
        return [self[key] for key in self]

    def items(self) -> Any:
        return [(key, self[key]) for key in self]

    def new_child(self, m: Any = None) -> Any:
        if m is None:
            m = {}
        return ChainMap(m, *self.maps)

    @property
    def parents(self) -> Any:
        return ChainMap(*self.maps[1:])


class UserDict:
    def __init__(self, dict: Any = None,
                 **kwargs: dict[str, Any]):
        self.data: Any = {}
        if dict is not None:
            self.update(dict)
        if kwargs:
            self.update(kwargs)

    def __getitem__(self, key: Any) -> Any:
        return self.data[key]

    def __setitem__(self, key: Any, value: Any) -> None:
        self.data[key] = value

    def __delitem__(self, key: Any) -> None:
        del self.data[key]

    def __contains__(self, key: Any) -> bool:
        return key in self.data

    def __len__(self) -> int:
        return len(self.data)

    def __iter__(self):
        return iter(list(self.data.keys()))

    def __repr__(self) -> str:
        return repr(self.data)

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, UserDict):
            return self.data == other.data
        if isinstance(other, dict):
            return self.data == other
        return NotImplemented

    def get(self, key: Any, default: Any = None) -> Any:
        return self.data.get(key, default)

    def pop(self, key: Any, default: Any = None) -> Any:
        if key in self.data:
            return self.data.pop(key)
        return default

    def popitem(self) -> Any:
        return self.data.popitem()

    def setdefault(self, key: Any, default: Any = None) -> Any:
        return self.data.setdefault(key, default)

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self.data[key] = other[key]
            else:
                for key, value in other:
                    self.data[key] = value
        for key in kwargs:
            self.data[key] = kwargs[key]

    def clear(self) -> None:
        self.data.clear()

    def copy(self) -> Any:
        result = UserDict()
        result.data = dict(self.data)
        return result

    def keys(self) -> Any:
        return list(self.data.keys())

    def values(self) -> Any:
        return list(self.data.values())

    def items(self) -> Any:
        return list(self.data.items())


class UserList:
    def __init__(self, initlist: Any = None):
        self.data: Any = list(initlist) if initlist else []

    def __getitem__(self, index: Any) -> Any:
        return self.data[index]

    def __setitem__(self, index: Any, value: Any) -> None:
        self.data[index] = value

    def __delitem__(self, index: Any) -> None:
        del self.data[index]

    def __len__(self) -> int:
        return len(self.data)

    def __iter__(self):
        return iter(list(self.data))

    def __contains__(self, item: Any) -> bool:
        return item in self.data

    def __repr__(self) -> str:
        return repr(self.data)

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, UserList):
            return self.data == other.data
        if isinstance(other, list):
            return self.data == other
        return NotImplemented

    def __add__(self, other: Any) -> Any:
        if isinstance(other, UserList):
            return UserList(self.data + other.data)
        if isinstance(other, list):
            return UserList(self.data + other)
        return NotImplemented

    def __radd__(self, other: Any) -> Any:
        if isinstance(other, list):
            return UserList(other + self.data)
        return NotImplemented

    def __mul__(self, n: int) -> Any:
        return UserList(self.data * n)

    def __rmul__(self, n: int) -> Any:
        return UserList(self.data * n)

    def append(self, item: Any) -> None:
        self.data.append(item)

    def extend(self, other: Any) -> None:
        self.data.extend(other)

    def insert(self, index: int, item: Any) -> None:
        self.data.insert(index, item)

    def remove(self, item: Any) -> None:
        self.data.remove(item)

    def pop(self, index: int = -1) -> Any:
        return self.data.pop(index)

    def clear(self) -> None:
        self.data.clear()

    def copy(self) -> Any:
        return UserList(self.data)

    def count(self, item: Any) -> int:
        return self.data.count(item)

    def index(self, item: Any, start: int = 0,
              stop: Any = None) -> int:
        if stop is None:
            return self.data.index(item, start)
        return self.data.index(item, start, stop)

    def reverse(self) -> None:
        self.data.reverse()

    def sort(self, key: Any = None,
             reverse: bool = False) -> None:
        self.data.sort(key=key, reverse=reverse)


class UserString:
    def __init__(self, seq: Any = ""):
        self.data: str = str(seq)

    def __getitem__(self, index: Any) -> Any:
        return self.data[index]

    def __len__(self) -> int:
        return len(self.data)

    def __iter__(self):
        return iter(self.data)

    def __contains__(self, item: Any) -> bool:
        return item in self.data

    def __str__(self) -> str:
        return self.data

    def __repr__(self) -> str:
        return repr(self.data)

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, UserString):
            return self.data == other.data
        if isinstance(other, str):
            return self.data == other
        return NotImplemented

    def __lt__(self, other: Any) -> bool:
        if isinstance(other, UserString):
            return self.data < other.data
        return self.data < other

    def __le__(self, other: Any) -> bool:
        if isinstance(other, UserString):
            return self.data <= other.data
        return self.data <= other

    def __gt__(self, other: Any) -> bool:
        if isinstance(other, UserString):
            return self.data > other.data
        return self.data > other

    def __ge__(self, other: Any) -> bool:
        if isinstance(other, UserString):
            return self.data >= other.data
        return self.data >= other

    def __add__(self, other: Any) -> Any:
        if isinstance(other, UserString):
            return UserString(self.data + other.data)
        if isinstance(other, str):
            return UserString(self.data + other)
        return NotImplemented

    def __radd__(self, other: Any) -> Any:
        if isinstance(other, str):
            return UserString(other + self.data)
        return NotImplemented

    def __mul__(self, n: int) -> Any:
        return UserString(self.data * n)

    def __rmul__(self, n: int) -> Any:
        return UserString(self.data * n)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.data, name)


class _FieldDescriptor:
    def __init__(self, index: int):
        self._index = index

    def __get__(self, obj: Any, objtype: Any = None) -> Any:
        if obj is None:
            return self
        return obj._values[self._index]


def namedtuple(typename: str, field_names: Any,
               defaults: Any = None, module: Any = None,
               rename: bool = False) -> Any:
    if isinstance(field_names, str):
        fields = field_names.replace(",", " ").split()
    else:
        fields = [str(f) for f in field_names]
    if rename:
        seen: Any = set()
        renamed: Any = []
        for index, name in enumerate(fields):
            if not name.isidentifier() or name in seen or \
                    name.startswith("_"):
                name = "_" + str(index)
            seen.add(name)
            renamed.append(name)
        fields = renamed
    for name in fields:
        if name.startswith("_") and not rename:
            raise ValueError(
                "Field names cannot start with an underscore: "
                + repr(name))
    if len(set(fields)) != len(fields):
        raise ValueError(
            "Encountered duplicate field name: "
            + repr(fields))
    field_defaults: Any = {}
    if defaults is not None:
        default_values = list(defaults)
        if len(default_values) > len(fields):
            raise TypeError(
                "Got more defaults than field names")
        for name, value in zip(
                fields[len(fields) - len(default_values):],
                default_values):
            field_defaults[name] = value

    # Not a tuple subclass (the native runtime cannot subclass
    # builtin containers); tuple behaviour is provided via
    # __getitem__/__iter__/__len__/__eq__/__hash__ over _values.
    # isinstance(point, tuple) is therefore False standalone.
    class _NamedTuple:
        _fields: Any = ()
        _field_defaults: Any = {}

        def __init__(self, *args: Any,
                     **kwargs: dict[str, Any]):
            values: Any = list(args)
            if len(values) > len(self._fields):
                raise TypeError(
                    self._arity_error.replace(
                        "{given}", str(len(values) + 1)))
            for index in range(len(values), len(self._fields)):
                name = self._fields[index]
                if name in kwargs:
                    values.append(kwargs.pop(name))
                elif name in self._field_defaults:
                    values.append(self._field_defaults[name])
                else:
                    raise TypeError(
                        "Missing required argument: " + repr(name))
            for name in kwargs:
                if name in self._fields:
                    raise TypeError(
                        "Got multiple values for argument: "
                        + repr(name))
                raise TypeError(
                    "Got unexpected field name: " + repr(name))
            self._values: Any = tuple(values)

        def __getattr__(self, name: str) -> Any:
            fields = self._fields
            for index in range(len(fields)):
                if fields[index] == name:
                    return self._values[index]
            raise AttributeError(name)

        def __repr__(self) -> str:
            parts = ", ".join(
                name + "=" + repr(value)
                for name, value in zip(self._fields, self._values))
            return self._typename + "(" + parts + ")"

        def __getitem__(self, index: Any) -> Any:
            return self._values[index]

        def __len__(self) -> int:
            return len(self._values)

        def __iter__(self):
            return list(self._values)

        def __contains__(self, item: Any) -> bool:
            return item in self._values

        def __eq__(self, other: Any) -> bool:
            other_values = getattr(other, "_values", None)
            if other_values is not None:
                return self._values == other_values
            return self._values == other

        def __ne__(self, other: Any) -> bool:
            result: Any = self.__eq__(other)
            if result is NotImplemented:
                return result
            return not result

        def __hash__(self) -> int:
            return hash(self._values)

        def __bool__(self) -> bool:
            return bool(self._values)

        def count(self, item: Any) -> int:
            return self._values.count(item)

        def index(self, item: Any) -> int:
            return self._values.index(item)

        def _asdict(self) -> Any:
            return {name: value
                    for name, value in zip(self._fields, self._values)}

        def _replace(self, **kwargs: dict[str, Any]) -> Any:
            values = self._asdict()
            for name in kwargs:
                if name not in values:
                    raise ValueError(
                        "Got unexpected field name: " + repr(name))
                values[name] = kwargs[name]
            return self._factory(
                *[values[name] for name in self._fields])

        @classmethod
        def _make(cls, iterable: Any) -> Any:
            values = list(iterable)
            if len(values) != len(cls._fields):
                raise TypeError(
                    "Expected " + str(len(cls._fields))
                    + " arguments, got " + str(len(values)))
            return cls(*values)

    _NamedTuple._factory = _NamedTuple
    _NamedTuple._typename = typename
    _NamedTuple._required = len(fields) - len(field_defaults)
    _NamedTuple._arity_error = (
        typename + ".__new__() takes from "
        + str(len(fields) - len(field_defaults) + 1) + " to "
        + str(len(fields) + 1)
        + " positional arguments but {given} were given")
    _NamedTuple._fields = tuple(fields)
    _NamedTuple._field_defaults = field_defaults
    _NamedTuple.__name__ = typename
    _NamedTuple.__qualname__ = typename
    if module is not None:
        _NamedTuple.__module__ = module
    # Field access via __getattr__ (descriptors set dynamically
    # are not invoked by the native runtime).
    return _NamedTuple
'''

_COLLECTIONS_ABC = r'''
# collections.abc subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).  Abstract base
# classes with the usual mixin methods; isinstance checks against
# builtin containers work via __instancecheck__ where the native
# runtime supports it, subclassing works for user classes.
from typing import Any

__all__ = [
    "Container", "Hashable", "Iterable", "Iterator", "Generator",
    "Sized", "Callable", "Collection", "Sequence",
    "MutableSequence", "Mapping", "MutableMapping", "Set",
    "MutableSet", "MappingView", "KeysView", "ItemsView",
    "ValuesView", "Awaitable", "Coroutine", "AsyncIterable",
    "AsyncIterator", "AsyncGenerator", "Reversible",
    "ByteString", "Buffer",
]


class Hashable:
    __slots__ = ()

    def __hash__(self) -> int:
        raise NotImplementedError


class Iterable:
    __slots__ = ()

    def __iter__(self) -> Any:
        raise NotImplementedError


class Iterator(Iterable):
    __slots__ = ()

    def __next__(self) -> Any:
        raise NotImplementedError

    def __iter__(self) -> Any:
        return self


class Sized:
    __slots__ = ()

    def __len__(self) -> int:
        raise NotImplementedError


class Container:
    __slots__ = ()

    def __contains__(self, item: Any) -> bool:
        raise NotImplementedError


class Callable:
    __slots__ = ()

    def __call__(self, *args: list[Any],
                 **kwargs: dict[str, Any]) -> Any:
        raise NotImplementedError


class Collection(Sized, Iterable, Container):
    __slots__ = ()


class Reversible(Iterable):
    __slots__ = ()

    def __reversed__(self) -> Any:
        raise NotImplementedError


class Generator(Iterator):
    __slots__ = ()

    def send(self, value: Any) -> Any:
        raise NotImplementedError

    def throw(self, typ: Any, val: Any = None,
              tb: Any = None) -> Any:
        raise NotImplementedError

    def close(self) -> None:
        try:
            self.throw(GeneratorExit)
        except (GeneratorExit, StopIteration):
            pass


class Sequence(Collection, Reversible):
    __slots__ = ()

    def __getitem__(self, index: Any) -> Any:
        raise NotImplementedError

    def __iter__(self) -> Any:
        index = 0
        while True:
            try:
                value = self[index]
            except IndexError:
                return
            yield value
            index += 1

    def __contains__(self, value: Any) -> bool:
        for item in self:
            if item is value or item == value:
                return True
        return False

    def __reversed__(self) -> Any:
        for index in range(len(self) - 1, -1, -1):
            yield self[index]

    def index(self, value: Any, start: int = 0,
              stop: Any = None) -> int:
        if stop is None:
            stop = len(self)
        index = start
        while index < stop:
            if self[index] is value or self[index] == value:
                return index
            index += 1
        raise ValueError(repr(value) + " is not in sequence")

    def count(self, value: Any) -> int:
        total = 0
        for item in self:
            if item is value or item == value:
                total += 1
        return total


class MutableSequence(Sequence):
    __slots__ = ()

    def __setitem__(self, index: Any, value: Any) -> None:
        raise NotImplementedError

    def __delitem__(self, index: Any) -> None:
        raise NotImplementedError

    def insert(self, index: int, value: Any) -> None:
        raise NotImplementedError

    def append(self, value: Any) -> None:
        self.insert(len(self), value)

    def extend(self, values: Any) -> None:
        for value in values:
            self.append(value)

    def pop(self, index: int = -1) -> Any:
        value = self[index]
        del self[index]
        return value

    def remove(self, value: Any) -> None:
        del self[self.index(value)]

    def clear(self) -> None:
        try:
            while True:
                self.pop()
        except IndexError:
            pass

    def reverse(self) -> None:
        left = 0
        right = len(self) - 1
        while left < right:
            self[left], self[right] = self[right], self[left]
            left += 1
            right -= 1

    def __iadd__(self, values: Any) -> Any:
        self.extend(values)
        return self


class Mapping(Collection):
    __slots__ = ()

    def __getitem__(self, key: Any) -> Any:
        raise NotImplementedError

    def __contains__(self, key: Any) -> bool:
        try:
            self[key]
        except KeyError:
            return False
        return True

    def keys(self) -> Any:
        return KeysView(self)

    def items(self) -> Any:
        return ItemsView(self)

    def values(self) -> Any:
        return ValuesView(self)

    def get(self, key: Any, default: Any = None) -> Any:
        try:
            return self[key]
        except KeyError:
            return default

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Mapping):
            return dict(self.items()) == dict(other.items())
        return NotImplemented

    def __ne__(self, other: Any) -> bool:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result


class MutableMapping(Mapping):
    __slots__ = ()

    def __setitem__(self, key: Any, value: Any) -> None:
        raise NotImplementedError

    def __delitem__(self, key: Any) -> None:
        raise NotImplementedError

    def pop(self, key: Any, default: Any = None) -> Any:
        try:
            value = self[key]
        except KeyError:
            return default
        del self[key]
        return value

    def popitem(self) -> Any:
        key = next(iter(self))
        value = self[key]
        del self[key]
        return (key, value)

    def clear(self) -> None:
        try:
            while True:
                self.popitem()
        except (KeyError, StopIteration):
            pass

    def update(self, other: Any = None,
               **kwargs: dict[str, Any]) -> None:
        if other is not None:
            if hasattr(other, "keys"):
                for key in other.keys():
                    self[key] = other[key]
            else:
                for key, value in other:
                    self[key] = value
        for key in kwargs:
            self[key] = kwargs[key]

    def setdefault(self, key: Any, default: Any = None) -> Any:
        try:
            return self[key]
        except KeyError:
            self[key] = default
            return default


class Set(Collection):
    __slots__ = ()

    def __le__(self, other: Any) -> bool:
        if not isinstance(other, Set):
            return NotImplemented
        if len(self) > len(other):
            return False
        for item in self:
            if item not in other:
                return False
        return True

    def __lt__(self, other: Any) -> bool:
        if not isinstance(other, Set):
            return NotImplemented
        return len(self) < len(other) and self.__le__(other)

    def __ge__(self, other: Any) -> bool:
        if not isinstance(other, Set):
            return NotImplemented
        if len(self) < len(other):
            return False
        for item in other:
            if item not in self:
                return False
        return True

    def __gt__(self, other: Any) -> bool:
        if not isinstance(other, Set):
            return NotImplemented
        return len(self) > len(other) and self.__ge__(other)

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Set):
            return NotImplemented
        return len(self) == len(other) and self.__le__(other)

    def __ne__(self, other: Any) -> bool:
        result: Any = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    def _from_iterable(self, iterable: Any) -> Any:
        return set(iterable)

    def __and__(self, other: Any) -> Any:
        return self._from_iterable(
            item for item in self if item in other)

    def __or__(self, other: Any) -> Any:
        result = set(self)
        result.update(other)
        return self._from_iterable(result)

    def __sub__(self, other: Any) -> Any:
        return self._from_iterable(
            item for item in self if item not in other)

    def __xor__(self, other: Any) -> Any:
        return (self - other) | (other - self)

    def isdisjoint(self, other: Any) -> bool:
        for item in other:
            if item in self:
                return False
        return True


class MutableSet(Set):
    __slots__ = ()

    def add(self, value: Any) -> None:
        raise NotImplementedError

    def discard(self, value: Any) -> None:
        raise NotImplementedError

    def remove(self, value: Any) -> None:
        if value not in self:
            raise KeyError(value)
        self.discard(value)

    def pop(self) -> Any:
        value = next(iter(self))
        self.discard(value)
        return value

    def clear(self) -> None:
        try:
            while True:
                self.pop()
        except (KeyError, StopIteration):
            pass

    def __ior__(self, other: Any) -> Any:
        for item in other:
            self.add(item)
        return self

    def __iand__(self, other: Any) -> Any:
        for item in list(self):
            if item not in other:
                self.discard(item)
        return self

    def __ixor__(self, other: Any) -> Any:
        for item in other:
            if item in self:
                self.discard(item)
            else:
                self.add(item)
        return self

    def __isub__(self, other: Any) -> Any:
        for item in other:
            self.discard(item)
        return self


class MappingView(Sized):
    __slots__ = ("_mapping",)

    def __init__(self, mapping: Any):
        self._mapping: Any = mapping

    def __len__(self) -> int:
        return len(self._mapping)

    def __repr__(self) -> str:
        return type(self).__name__ + "(" + repr(self._mapping) + ")"


class KeysView(MappingView, Set):
    __slots__ = ()

    def __contains__(self, key: Any) -> bool:
        return key in self._mapping

    def __iter__(self) -> Any:
        return iter(self._mapping)


class ItemsView(MappingView, Set):
    __slots__ = ()

    def __contains__(self, item: Any) -> bool:
        key, value = item
        try:
            found = self._mapping[key]
        except KeyError:
            return False
        return found is value or found == value

    def __iter__(self) -> Any:
        for key in self._mapping:
            yield (key, self._mapping[key])


class ValuesView(MappingView, Collection):
    __slots__ = ()

    def __contains__(self, value: Any) -> bool:
        for key in self._mapping:
            item = self._mapping[key]
            if item is value or item == value:
                return True
        return False

    def __iter__(self) -> Any:
        for key in self._mapping:
            yield self._mapping[key]


class Awaitable:
    __slots__ = ()

    def __await__(self) -> Any:
        raise NotImplementedError


class Coroutine(Awaitable):
    __slots__ = ()

    def send(self, value: Any) -> Any:
        raise NotImplementedError

    def throw(self, typ: Any, val: Any = None,
              tb: Any = None) -> Any:
        raise NotImplementedError

    def close(self) -> None:
        try:
            self.throw(GeneratorExit)
        except (GeneratorExit, StopIteration):
            pass


class AsyncIterable:
    __slots__ = ()

    def __aiter__(self) -> Any:
        raise NotImplementedError


class AsyncIterator(AsyncIterable):
    __slots__ = ()

    def __anext__(self) -> Any:
        raise NotImplementedError

    def __aiter__(self) -> Any:
        return self


class AsyncGenerator(AsyncIterator):
    __slots__ = ()

    def asend(self, value: Any) -> Any:
        raise NotImplementedError

    def athrow(self, typ: Any, val: Any = None,
               tb: Any = None) -> Any:
        raise NotImplementedError

    def aclose(self) -> Any:
        raise NotImplementedError


class ByteString(Sequence):
    __slots__ = ()


class Buffer:
    __slots__ = ()
'''

_TEMPFILE = r'''
# tempfile subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  Real files/directories
# under $TMPDIR (or /tmp), created with O_EXCL and random names
# from os.urandom.  NamedTemporaryFile/TemporaryFile return real
# file objects; delete=True removes on close, delete=False keeps.
# SpooledTemporaryFile keeps data in memory (io.BytesIO/TextIO
# behaviour via a real temp file once rolled over is simplified:
# it is always a real file, documented).
import os
import shutil
from typing import Any

__all__ = [
    "gettempdir", "gettempprefix", "mkstemp", "mkdtemp",
    "mktemp", "NamedTemporaryFile", "TemporaryFile",
    "SpooledTemporaryFile", "TemporaryDirectory", "tempdir",
]

tempdir: str = ""
_counter = 0
_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789_"


def gettempdir() -> str:
    global tempdir
    if tempdir:
        return tempdir
    for name in ("TMPDIR", "TEMP", "TMP"):
        value = os.environ.get(name)
        if value and os.path.isdir(value):
            tempdir = value
            return value
    tempdir = "/tmp"
    return tempdir


def gettempprefix() -> str:
    return "tmp"


def _random_name() -> str:
    global _counter
    _counter += 1
    raw = os.urandom(6)
    suffix = "".join(_CHARS[b % len(_CHARS)] for b in raw)
    return suffix + str(os.getpid() % 1000) + str(_counter)


def _make_candidate(prefix: str, suffix: str,
                    dir: str) -> str:
    dir_text: str = gettempdir() if not dir else dir
    name: str = prefix + _random_name() + suffix
    return os.path.join(dir_text, name)


def mkstemp(suffix: str = "", prefix: str = "tmp",
            dir: str = "", text: bool = False) -> tuple[int, str]:
    for _attempt in range(100):
        path = _make_candidate(prefix, suffix, dir)
        try:
            fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_EXCL,
                         0o600)
        except FileExistsError:
            continue
        return (fd, path)
    raise FileExistsError("No usable temporary file name found")


def mkdtemp(suffix: str = "", prefix: str = "tmp",
            dir: str = "") -> str:
    for _attempt in range(100):
        path = _make_candidate(prefix, suffix, dir)
        try:
            os.mkdir(path)
            os.chmod(path, 0o700)
        except FileExistsError:
            continue
        return path
    raise FileExistsError(
        "No usable temporary directory name found")


def mktemp(suffix: str = "", prefix: str = "tmp",
           dir: str = "") -> str:
    # Unsafe like CPython's; kept for compatibility.
    return _make_candidate(prefix, suffix, dir)


class _TemporaryFileWrapper:
    def __init__(self, file, name: str, delete: bool):
        self._file = file
        self.name = name
        self._delete = delete
        self._closed = False

    def __getattr__(self, attr: str) -> Any:
        return getattr(self._file, attr)

    def __enter__(self) -> _TemporaryFileWrapper:
        return self

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> None:
        self.close()

    def __iter__(self) -> Any:
        return iter(self._file)

    def write(self, data: Any) -> Any:
        return self._file.write(data)

    def writelines(self, lines: Any) -> None:
        self._file.writelines(lines)

    def read(self, size: int = -1) -> Any:
        return self._file.read(size)

    def readline(self, size: int = -1) -> Any:
        return self._file.readline(size)

    def readlines(self) -> Any:
        return self._file.readlines()

    def flush(self) -> None:
        self._file.flush()

    def seek(self, offset: int, whence: int = 0) -> Any:
        return self._file.seek(offset, whence)

    def tell(self) -> Any:
        return self._file.tell()

    def truncate(self, size: Any = None) -> Any:
        if size is None:
            return self._file.truncate()
        return self._file.truncate(size)

    def fileno(self) -> Any:
        return self._file.fileno()

    def isatty(self) -> bool:
        return self._file.isatty()

    def close(self) -> None:
        if self._closed:
            return None
        self._closed = True
        try:
            self._file.close()
        finally:
            if self._delete:
                try:
                    os.unlink(self.name)
                except OSError:
                    pass

    @property
    def closed(self) -> bool:
        return self._closed


def NamedTemporaryFile(mode: str = "w+b", buffering: int = -1,
                       encoding: Any = None, newline: Any = None,
                       suffix: str = "", prefix: str = "tmp",
                       dir: str = "", delete: bool = True,
                       errors: Any = None) -> _TemporaryFileWrapper:
    fd, path = mkstemp(suffix, prefix, dir)
    os.close(fd)
    if encoding is None and errors is None and newline is None:
        file = open(path, mode)
    else:
        file = open(path, mode, encoding=encoding, errors=errors,
                    newline=newline)
    return _TemporaryFileWrapper(file, path, delete)


def TemporaryFile(mode: str = "w+b", buffering: int = -1,
                  encoding: Any = None, newline: Any = None,
                  suffix: str = "", prefix: str = "tmp",
                  dir: str = "", errors: Any = None) -> _TemporaryFileWrapper:
    # CPython unlinks immediately; we delete on close instead
    # (observable only via the directory listing).
    return NamedTemporaryFile(mode, buffering, encoding, newline,
                              suffix, prefix, dir, True, errors)


def SpooledTemporaryFile(max_size: int = 0, mode: str = "w+b",
                         buffering: int = -1,
                         encoding: Any = None,
                         newline: Any = None,
                         suffix: str = "", prefix: str = "tmp",
                         dir: str = "",
                         errors: Any = None) -> _TemporaryFileWrapper:
    return NamedTemporaryFile(mode, buffering, encoding, newline,
                              suffix, prefix, dir, True, errors)


class TemporaryDirectory:
    def __init__(self, suffix: str = "", prefix: str = "tmp",
                 dir: str = "", ignore_cleanup_errors: bool = False):
        self._ignore = ignore_cleanup_errors
        self.name = mkdtemp(suffix, prefix, dir)
        self._closed = False

    def __enter__(self) -> str:
        return self.name

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> None:
        self.cleanup()

    def cleanup(self) -> None:
        if self._closed:
            return None
        self._closed = True
        try:
            shutil.rmtree(self.name)
        except OSError:
            if not self._ignore:
                raise
'''

_EMAIL = r'''
# email subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib package is used).  Only the submodules
# email.utils and email.message (basic) are provided; importing
# other email.* submodules raises ModuleNotFoundError standalone.
__all__: list = []
'''

_EMAIL_UTILS = r'''
# email.utils subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).
#
# formatdate/parsedate/parsedate_tz/parsedate_to_datetime/
# mktime_tz (RFC 2822 dates), parseaddr/formataddr/getaddresses,
# make_msgid, quote.  Date parsing accepts the common RFC 2822
# forms (optional weekday, 2/4-digit year, named/numeric zones,
# comments stripped); obsolete zone names map like CPython.
import os
import re
import time
from datetime import datetime, timedelta, timezone
from typing import Any

__all__ = [
    "formatdate", "parsedate", "parsedate_tz",
    "parsedate_to_datetime", "mktime_tz", "parseaddr",
    "formataddr", "getaddresses", "make_msgid", "quote",
    "format_datetime", "localtime",
]

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul",
           "Aug", "Sep", "Oct", "Nov", "Dec"]
_WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_ZONE_OFFSETS = {
    "UT": 0, "UTC": 0, "GMT": 0, "Z": 0,
    "EST": -5 * 3600, "EDT": -4 * 3600,
    "CST": -6 * 3600, "CDT": -5 * 3600,
    "MST": -7 * 3600, "MDT": -6 * 3600,
    "PST": -8 * 3600, "PDT": -7 * 3600,
}


def formatdate(timeval: Any = None, localtime: bool = False,
               usegmt: bool = False) -> str:
    if timeval is None:
        timeval = time.time()
    if usegmt:
        localtime = False
    if localtime:
        parts: Any = time.localtime(timeval)
        offset = -time.timezone
        if time.daylight and parts[8]:
            offset = -time.altzone
        sign = "+" if offset >= 0 else "-"
        offset = abs(offset)
        zone = sign + "%02d%02d" % (offset // 3600,
                                     (offset % 3600) // 60)
    else:
        parts = time.gmtime(timeval)
        zone = "-0000"
        if usegmt:
            zone = "GMT"
    return "%s, %02d %s %04d %02d:%02d:%02d %s" % (
        _WEEKDAYS[parts[6]], parts[2],
        _MONTHS[parts[1] - 1], parts[0],
        parts[3], parts[4], parts[5], zone)


def format_datetime(dt: Any, usegmt: bool = False) -> str:
    if dt.tzinfo is None:
        zone = "-0000"
    else:
        offset = dt.utcoffset()
        seconds = int(offset.total_seconds()) if offset else 0
        if usegmt and seconds == 0:
            zone = "GMT"
        else:
            sign = "+" if seconds >= 0 else "-"
            seconds = abs(seconds)
            zone = sign + "%02d%02d" % (seconds // 3600,
                                         (seconds % 3600) // 60)
    return "%s, %02d %s %04d %02d:%02d:%02d %s" % (
        _WEEKDAYS[dt.weekday()], dt.day, _MONTHS[dt.month - 1],
        dt.year, dt.hour, dt.minute, dt.second, zone)


def localtime(dt: Any = None) -> Any:
    if dt is None:
        return datetime.now(timezone.utc).astimezone()
    if dt.tzinfo is None:
        raise ValueError("localtime() cannot be applied to a "
                         "naive datetime")
    return dt.astimezone()


def _strip_comments(text: str) -> str:
    out: Any = []
    depth = 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            if depth > 0:
                depth -= 1
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def parsedate_tz(data: str) -> Any:
    if not data:
        return None
    text = _strip_comments(data).strip()
    # Drop weekday prefix.
    if "," in text:
        head, _sep, rest = text.partition(",")
        if head.strip()[:3].title() in _WEEKDAYS:
            text = rest.strip()
    fields = text.split()
    if len(fields) < 4:
        return None
    try:
        day = int(fields[0])
        month_name = fields[1][:3].title()
        if month_name not in _MONTHS:
            return None
        month = _MONTHS.index(month_name) + 1
        year = int(fields[2])
        if year < 100:
            year += 2000 if year < 70 else 1900
        time_parts = fields[3].split(":")
        hour = int(time_parts[0])
        minute = int(time_parts[1]) if len(time_parts) > 1 else 0
        second = int(time_parts[2]) if len(time_parts) > 2 else 0
    except (ValueError, IndexError):
        return None
    offset: Any = None
    if len(fields) > 4:
        zone = fields[4].upper()
        if zone in _ZONE_OFFSETS:
            offset = _ZONE_OFFSETS[zone]
        elif len(zone) == 5 and zone[0] in "+-" and \
                zone[1:].isdigit():
            sign = 1 if zone[0] == "+" else -1
            offset = sign * (int(zone[1:3]) * 3600
                             + int(zone[3:5]) * 60)
        elif len(zone) == 1 and zone.isalpha():
            offset = 0
    return (year, month, day, hour, minute, second, 0, 1, -1,
            offset)


def parsedate(data: str) -> Any:
    result = parsedate_tz(data)
    if result is None:
        return None
    return result[:9]


def mktime_tz(data: Any) -> Any:
    if data[9] is None:
        return time.mktime(data[:9])
    utc = datetime(data[0], data[1], data[2], data[3], data[4],
                   data[5], tzinfo=timezone.utc)
    result = utc.timestamp() - data[9]
    if result == int(result):
        return int(result)
    return result


def parsedate_to_datetime(data: str) -> Any:
    result = parsedate_tz(data)
    if result is None:
        raise ValueError("Invalid date value or format "
                         + repr(data))
    offset = result[9]
    if offset is None:
        return datetime(result[0], result[1], result[2],
                        result[3], result[4], result[5])
    tz = timezone(timedelta(seconds=offset))
    return datetime(result[0], result[1], result[2], result[3],
                    result[4], result[5], tzinfo=tz)


def quote(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def parseaddr(addr: str) -> Any:
    if not addr:
        return ("", "")
    text = _strip_comments(addr).strip()
    match = re.match(r"^(.*?)<([^<>]*)>\s*$", text)
    if match is not None:
        name = match.group(1).strip()
        if len(name) >= 2 and name[0] == '"' and name[-1] == '"':
            name = name[1:-1].replace('\\"', '"').replace(
                "\\\\", "\\")
        return (name, match.group(2).strip())
    if "@" in text and " " not in text:
        return ("", text)
    parts = text.rsplit(None, 1)
    if len(parts) == 2 and "@" in parts[1]:
        return (parts[0].strip().strip('"'), parts[1].strip())
    return ("", text)


def formataddr(pair: Any, charset: str = "utf-8") -> str:
    name, address = pair
    if name:
        if re.search(r'[][\\()<>@,:;".]', name) is not None:
            name = '"' + quote(name) + '"'
        return name + " <" + address + ">"
    return address


def getaddresses(fieldvalues: Any) -> Any:
    result: Any = []
    for value in fieldvalues:
        for part in value.split(","):
            part = part.strip()
            if part:
                result.append(parseaddr(part))
    return result


def make_msgid(idstring: Any = None, domain: Any = None) -> str:
    if domain is None:
        domain = "pyaot.local"
    unique = str(time.time()) + "." + str(os.getpid()) + "." \
        + os.urandom(4).hex()
    if idstring:
        unique = idstring + "." + unique
    return "<" + unique + "@" + domain + ">"
'''

_EMAIL_MESSAGE = r'''
# email.message subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib module is used).  Basic Message:
# header storage (case-insensitive lookup, multi-value), payload
# get/set, walk/is_multipart for list payloads, as_string.
# Full MIME parsing/generation is not provided standalone.
from typing import Any

__all__ = ["Message"]


class Message:
    def __init__(self, policy: Any = None):
        self._names: Any = []
        self._values: Any = []
        self._payload: Any = None
        self.policy: Any = policy
        self.preamble: Any = None
        self.epilogue: Any = None
        self.defects: Any = []

    def __setitem__(self, name: str, value: str) -> None:
        self._names.append(name)
        self._values.append(value)

    def __getitem__(self, name: str) -> Any:
        return self.get(name)

    def __delitem__(self, name: str) -> None:
        lower = name.lower()
        names: Any = []
        values: Any = []
        for index in range(len(self._names)):
            if self._names[index].lower() != lower:
                names.append(self._names[index])
                values.append(self._values[index])
        self._names = names
        self._values = values

    def __contains__(self, name: str) -> bool:
        lower = name.lower()
        for n in self._names:
            if n.lower() == lower:
                return True
        return False

    def __len__(self) -> int:
        return len(self._names)

    def __iter__(self):
        return list(self._names)

    def keys(self) -> Any:
        return list(self._names)

    def values(self) -> Any:
        return list(self._values)

    def items(self) -> Any:
        result: Any = []
        for index in range(len(self._names)):
            result.append((self._names[index],
                           self._values[index]))
        return result

    def get(self, name: str, failobj: Any = None) -> Any:
        lower = name.lower()
        for index in range(len(self._names)):
            if self._names[index].lower() == lower:
                return self._values[index]
        return failobj

    def get_all(self, name: str, failobj: Any = None) -> Any:
        lower = name.lower()
        result: Any = []
        for index in range(len(self._names)):
            if self._names[index].lower() == lower:
                result.append(self._values[index])
        return result if result else failobj

    def add_header(self, name: str, value: str,
                   **params: dict[str, Any]) -> None:
        parts = [value]
        for key in params:
            parts.append(key.replace("_", "-") + '="'
                         + str(params[key]) + '"')
        self[name] = "; ".join(parts)

    def replace_header(self, name: str, value: str) -> None:
        lower = name.lower()
        found = False
        names: Any = []
        values: Any = []
        for index in range(len(self._names)):
            if self._names[index].lower() == lower:
                if not found:
                    names.append(self._names[index])
                    values.append(value)
                    found = True
            else:
                names.append(self._names[index])
                values.append(self._values[index])
        if not found:
            raise KeyError(name)
        self._names = names
        self._values = values

    def get_payload(self, i: Any = None, decode: bool = False) -> Any:
        if i is None:
            return self._payload
        return self._payload[i]

    def set_payload(self, payload: Any,
                    charset: Any = None) -> None:
        self._payload = payload

    def is_multipart(self) -> bool:
        return isinstance(self._payload, list)

    def attach(self, payload: Any) -> None:
        if self._payload is None:
            self._payload = []
        self._payload.append(payload)

    def walk(self) -> Any:
        yield self
        if self.is_multipart():
            for part in self._payload:
                for sub in part.walk():
                    yield sub

    def get_content_type(self) -> str:
        value = self.get("Content-Type", "text/plain")
        return value.split(";")[0].strip().lower()

    def get_content_maintype(self) -> str:
        return self.get_content_type().split("/")[0]

    def get_content_subtype(self) -> str:
        parts = self.get_content_type().split("/")
        return parts[1] if len(parts) > 1 else ""

    def get_params(self, failobj: Any = None,
                   header: str = "content-type",
                   unquote: bool = True) -> Any:
        value = self.get(header)
        if value is None:
            return failobj
        parts = value.split(";")
        result: Any = [(parts[0].strip().lower(), "")]
        for part in parts[1:]:
            if "=" in part:
                key, _sep, val = part.partition("=")
                val = val.strip()
                if unquote and len(val) >= 2 and \
                        val[0] == '"' and val[-1] == '"':
                    val = val[1:-1]
                result.append((key.strip().lower(), val))
        return result

    def get_param(self, param: str, failobj: Any = None,
                  header: str = "content-type",
                  unquote: bool = True) -> Any:
        params = self.get_params(None, header, unquote)
        if params is None:
            return failobj
        for pair in params[1:]:
            if pair[0] == param.lower():
                return pair[1]
        return failobj

    def get_filename(self, failobj: Any = None) -> Any:
        name = self.get_param("filename", None,
                              "content-disposition")
        if name is not None:
            return name
        return self.get_param("name", failobj)

    def get_charset(self) -> Any:
        return self.get_param("charset")

    def set_charset(self, charset: Any) -> None:
        self.replace_header(
            "Content-Type",
            self.get_content_type() + '; charset="'
            + str(charset) + '"')

    def as_string(self, unixfrom: bool = False,
                  maxheaderlen: int = 0,
                  policy: Any = None) -> str:
        lines: Any = []
        for index in range(len(self._names)):
            lines.append(self._names[index] + ": "
                         + self._values[index])
        lines.append("")
        if self.is_multipart():
            for part in self._payload:
                lines.append(part.as_string())
        elif self._payload is not None:
            lines.append(str(self._payload))
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.as_string()
'''

_CONCURRENT = r'''
# concurrent subset (embedded pyaot shim, standalone only;
# under --ffi the real stdlib package is used).  See
# concurrent.futures for the sequential-executor limits.
__all__: list = []
'''

_CONCURRENT_FUTURES = r'''
# concurrent.futures subset (embedded pyaot shim, standalone
# only; under --ffi the real stdlib module is used).
#
# HONEST LIMIT: the native runtime is single-threaded, so
# ThreadPoolExecutor runs submitted work SEQUENTIALLY in the
# submitting thread and returns already-completed Futures.
# Results, exceptions, as_completed/wait ordering by submission,
# and map() semantics match CPython for pure functions; there is
# no parallelism and no speedup, and work that blocks waiting
# for another submitted task will deadlock-free complete in
# order instead.  ProcessPoolExecutor raises NotImplementedError
# (no fake processes).  Future itself is a real state machine
# with callbacks, cancellation of pending futures, and
# result/exception timeouts (already-done futures never block).
import time
from typing import Any

__all__ = [
    "Future", "Executor", "ThreadPoolExecutor",
    "ProcessPoolExecutor", "wait", "as_completed",
    "CancelledError", "TimeoutError", "BrokenExecutor",
    "ALL_COMPLETED", "FIRST_COMPLETED", "FIRST_EXCEPTION",
]

ALL_COMPLETED = "ALL_COMPLETED"
FIRST_COMPLETED = "FIRST_COMPLETED"
FIRST_EXCEPTION = "FIRST_EXCEPTION"

class CancelledError(Exception):
    pass


class TimeoutError(Exception):
    pass


class BrokenExecutor(RuntimeError):
    pass


class Future:
    def __init__(self):
        self._state = "PENDING"
        self._result: Any = None
        self._exception: Any = None
        self._callbacks: Any = []

    def cancel(self) -> bool:
        if self._state in ("RUNNING", "FINISHED"):
            return False
        if self._state == "CANCELLED":
            return True
        self._state = "CANCELLED"
        self._invoke_callbacks()
        return True

    def cancelled(self) -> bool:
        return self._state == "CANCELLED"

    def running(self) -> bool:
        return self._state == "RUNNING"

    def done(self) -> bool:
        return self._state in ("CANCELLED", "FINISHED")

    def _invoke_callbacks(self) -> None:
        callbacks = self._callbacks
        self._callbacks = []
        for callback in callbacks:
            callback(self)

    def add_done_callback(self, fn: Any) -> None:
        if self.done():
            fn(self)
        else:
            self._callbacks.append(fn)

    def result(self, timeout: Any = None) -> Any:
        if self._state == "CANCELLED":
            raise CancelledError()
        if self._state == "FINISHED":
            if self._exception is not None:
                raise self._exception
            return self._result
        raise TimeoutError()

    def exception(self, timeout: Any = None) -> Any:
        if self._state == "CANCELLED":
            raise CancelledError()
        if self._state == "FINISHED":
            return self._exception
        raise TimeoutError()

    def set_running_or_notify_cancel(self) -> bool:
        if self._state == "CANCELLED":
            return False
        if self._state == "PENDING":
            self._state = "RUNNING"
            return True
        raise RuntimeError(
            "Future in unexpected state: " + self._state)

    def set_result(self, result: Any) -> None:
        if self._state in ("CANCELLED", "FINISHED"):
            raise RuntimeError(
                "Future in unexpected state: " + self._state)
        self._result = result
        self._state = "FINISHED"
        self._invoke_callbacks()

    def set_exception(self, exception: Any) -> None:
        if self._state in ("CANCELLED", "FINISHED"):
            raise RuntimeError(
                "Future in unexpected state: " + self._state)
        self._exception = exception
        self._state = "FINISHED"
        self._invoke_callbacks()

    def __repr__(self) -> str:
        if self._state == "FINISHED":
            if self._exception is not None:
                return "<Future at " + hex(id(self)) \
                    + " state=finished raised " \
                    + type(self._exception).__name__ + ">"
            return "<Future at " + hex(id(self)) \
                + " state=finished returned " \
                + type(self._result).__name__ + ">"
        return "<Future at " + hex(id(self)) + " state=" \
            + self._state.lower() + ">"


class Executor:
    def submit(self, fn: Any, /, *args: list[Any],
               **kwargs: dict[str, Any]) -> Any:
        raise NotImplementedError

    def map(self, fn: Any, *iterables: list[Any],
            timeout: Any = None, chunksize: int = 1) -> Any:
        columns: Any = [list(iterable) for iterable in iterables]
        futures: Any = []
        if columns:
            for index in range(len(columns[0])):
                args = [column[index] for column in columns]
                futures.append(self.submit(fn, *args))
        return iter([future.result(timeout)
                     for future in futures])

    def shutdown(self, wait: bool = True,
                 cancel_futures: bool = False) -> None:
        return None

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc: Any,
                 tb: Any) -> None:
        self.shutdown(wait=True)


class ThreadPoolExecutor(Executor):
    """Sequential executor (see module notes): submit() runs the
    callable immediately in this thread."""

    def __init__(self, max_workers: Any = None,
                 thread_name_prefix: str = "",
                 initializer: Any = None,
                 initargs: Any = ()):
        self._max_workers = max_workers
        self._shutdown = False
        if initializer is not None:
            initializer(*initargs)

    def submit(self, fn: Any, /, *args: list[Any],
               **kwargs: dict[str, Any]) -> Any:
        if self._shutdown:
            raise RuntimeError(
                "cannot schedule new futures after shutdown")
        future = Future()
        future.set_running_or_notify_cancel()
        try:
            result = fn(*args, **kwargs)
        except BaseException as exc:
            future.set_exception(exc)
        else:
            future.set_result(result)
        return future

    def shutdown(self, wait: bool = True,
                 cancel_futures: bool = False) -> None:
        self._shutdown = True


class ProcessPoolExecutor(Executor):
    def __init__(self, max_workers: Any = None,
                 mp_context: Any = None,
                 initializer: Any = None,
                 initargs: Any = (),
                 max_tasks_per_child: Any = None):
        raise NotImplementedError(
            "ProcessPoolExecutor is not available in the "
            "standalone pyaot runtime; use --ffi")


def wait(fs: Any, timeout: Any = None,
         return_when: str = ALL_COMPLETED) -> Any:
    done: Any = set()
    not_done: Any = set()
    for future in fs:
        if future.done():
            done.add(future)
        else:
            not_done.add(future)
    return (done, not_done)


def as_completed(fs: Any, timeout: Any = None) -> Any:
    # Sequential executor: futures complete in submission order.
    for future in fs:
        yield future
'''

_XML = r'''
# xml subset (embedded pyaot shim, standalone only; under --ffi
# the real stdlib package is used).  Only xml.etree.ElementTree
# is provided; xml.sax/xml.dom are not (g4f does not use them).
__all__: list = []
'''

_XML_ETREE = r'''
# xml.etree subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib package is used).  See
# xml.etree.ElementTree for the supported surface.
__all__: list = []
'''

_XML_ETREE_ELEMENTTREE = r'''
# xml.etree.ElementTree subset (embedded pyaot shim, standalone
# only; under --ffi the real stdlib module is used).
#
# A real XML parser: elements/attributes/text/tail, namespaces
# (tags and attribute names become "{uri}local" like CPython),
# CDATA, character/entity references (the five predefined plus
# numeric), comments and processing instructions (skipped unless
# insert_comments/insert_pis via XMLParser), DOCTYPE skipped
# (internal entities are NOT expanded -- undefined entities are
# a ParseError, like expat without external DTD).
# Element API: append/extend/insert/remove/clear, get/set/keys/
# items, find/findall/findtext/iterfind with the common path
# forms (tag, ./tag, .//tag, *, {uri}tag, prefix:tag with a
# namespaces dict, tag[@attr], tag[@attr='value'], tag[n],
# tag[last()]), iter/itertext, tostring/tostringlist, indent,
# ElementTree parse/write, SubElement, Comment,
# ProcessingInstruction, register_namespace.
# Limits: no DTD validation/entity expansion, no incremental
# pull parser (XMLPullParser raises NotImplementedError),
# iterparse reads the whole input, default-namespace
# serialization uses ns0:-style prefixes unless registered.
import re
from typing import Any

__all__ = [
    "Element", "SubElement", "ElementTree", "Comment",
    "ProcessingInstruction", "PI", "ParseError", "XMLParser",
    "XMLPullParser", "TreeBuilder", "fromstring",
    "fromstringlist", "XML", "tostring", "tostringlist",
    "parse", "iterparse", "indent", "register_namespace",
    "dump", "QName", "canonicalize",
]

_namespace_map: Any = {}
_namespace_prefixes: Any = {}


def register_namespace(prefix: str, uri: str) -> None:
    if re.match(r"ns\d+$", prefix) is not None:
        raise ValueError("Prefix format reserved for internal use")
    _namespace_map[uri] = prefix
    _namespace_prefixes[prefix] = uri


class ParseError(SyntaxError):
    # Message stored explicitly: the native runtime does not
    # preserve SyntaxError args for str().
    def __init__(self, message: str = ""):
        self._message = message

    def __str__(self) -> str:
        return self._message


class QName:
    def __init__(self, text_or_uri: Any, tag: Any = None):
        if tag is not None:
            self.text = "{" + text_or_uri + "}" + tag
        else:
            self.text = text_or_uri

    def __str__(self) -> str:
        return self.text

    def __repr__(self) -> str:
        return "<QName " + repr(self.text) + ">"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, QName):
            return self.text == other.text
        if isinstance(other, str):
            return self.text == other
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self.text)


def _qname_text(value: Any) -> str:
    if isinstance(value, QName):
        return value.text
    return value


class Element:
    def __init__(self, tag: Any, attrib: Any = None,
                 **extra: dict[str, Any]):
        self.tag: Any = _qname_text(tag)
        self.attrib: Any = {}
        if attrib:
            for key in attrib:
                self.attrib[_qname_text(key)] = attrib[key]
        for key in extra:
            self.attrib[key] = extra[key]
        self.text: Any = None
        self.tail: Any = None
        self._children: Any = []

    def __repr__(self) -> str:
        return "<Element " + repr(self.tag) + " at " \
            + hex(id(self)) + ">"

    def __len__(self) -> int:
        return len(self._children)

    def __getitem__(self, index: Any) -> Any:
        return self._children[index]

    def __setitem__(self, index: Any, element: Any) -> None:
        self._children[index] = element

    def __delitem__(self, index: Any) -> None:
        del self._children[index]

    def __iter__(self) -> Any:
        return iter(list(self._children))

    def __bool__(self) -> bool:
        return True

    def append(self, element: Any) -> None:
        self._children.append(element)

    def extend(self, elements: Any) -> None:
        for element in elements:
            self._children.append(element)

    def insert(self, index: int, element: Any) -> None:
        self._children.insert(index, element)

    def remove(self, element: Any) -> None:
        self._children.remove(element)

    def clear(self) -> None:
        self.attrib.clear()
        self._children.clear()
        self.text = None
        self.tail = None

    def get(self, key: Any, default: Any = None) -> Any:
        return self.attrib.get(_qname_text(key), default)

    def set(self, key: Any, value: Any) -> None:
        self.attrib[_qname_text(key)] = value

    def keys(self) -> Any:
        return list(self.attrib.keys())

    def items(self) -> Any:
        return list(self.attrib.items())

    def iter(self, tag: Any = None) -> Any:
        wanted = _qname_text(tag) if tag is not None else None
        if wanted is None or wanted == "*" or self.tag == wanted:
            yield self
        for child in self._children:
            for descendant in child.iter(tag):
                yield descendant

    def itertext(self) -> Any:
        if self.text:
            yield self.text
        for child in self._children:
            for text in child.itertext():
                yield text
            if child.tail:
                yield child.tail

    def find(self, path: str, namespaces: Any = None) -> Any:
        for element in self.iterfind(path, namespaces):
            return element
        return None

    def findall(self, path: str, namespaces: Any = None) -> Any:
        return list(self.iterfind(path, namespaces))

    def findtext(self, path: str, default: Any = None,
                 namespaces: Any = None) -> Any:
        element = self.find(path, namespaces)
        if element is None:
            return default
        return element.text if element.text is not None else ""

    def iterfind(self, path: str,
                 namespaces: Any = None) -> Any:
        for element in _find_path(self, path, namespaces):
            yield element

    def makeelement(self, tag: Any, attrib: Any) -> Any:
        return Element(tag, attrib)


def SubElement(parent: Any, tag: Any, attrib: Any = None,
               **extra: dict[str, Any]) -> Any:
    element = Element(tag, attrib, **extra)
    parent.append(element)
    return element


def Comment(text: Any = None) -> Any:
    element = Element(Comment)
    element.text = text
    return element


def ProcessingInstruction(target: str, text: Any = None) -> Any:
    element = Element(ProcessingInstruction)
    element.text = target + (" " + text if text else "")
    return element


PI = ProcessingInstruction


def _split_tag(tag: str) -> Any:
    if tag.startswith("{"):
        uri, _sep, local = tag[1:].partition("}")
        return (uri, local)
    return (None, tag)


def _resolve_path_tag(tag: str, namespaces: Any) -> str:
    if tag == "*" or tag.startswith("{"):
        return tag
    if ":" in tag:
        prefix, _sep, local = tag.partition(":")
        if namespaces and prefix in namespaces:
            return "{" + namespaces[prefix] + "}" + local
        if prefix in _namespace_prefixes:
            return "{" + _namespace_prefixes[prefix] + "}" + local
        raise SyntaxError("prefix " + repr(prefix)
                          + " not found in prefix map")
    if namespaces and "" in namespaces:
        return "{" + namespaces[""] + "}" + tag
    return tag


def _match_step(element: Any, step: str, namespaces: Any) -> bool:
    # step forms: tag, *, tag[@attr], tag[@attr='v'], tag[n],
    # tag[last()], tag[.='text'] handled by caller for position.
    predicate = None
    tag = step
    if "[" in step and step.endswith("]"):
        tag, _sep, rest = step.partition("[")
        predicate = rest[:-1]
    wanted = _resolve_path_tag(tag, namespaces) if tag else "*"
    if wanted != "*" and element.tag != wanted:
        return False
    if predicate is None:
        return True
    if predicate.startswith("@"):
        body = predicate[1:]
        if "=" in body:
            name, _sep, value = body.partition("=")
            value = value.strip().strip("'\"")
            name = _resolve_path_tag(name.strip(), namespaces)
            return element.get(name) == value
        name = _resolve_path_tag(body.strip(), namespaces)
        return name in element.attrib
    if predicate.startswith(".="):
        value = predicate[2:].strip().strip("'\"")
        return (element.text or "") == value
    if predicate.isdigit() or predicate == "last()":
        return True
    return True


def _find_path(root: Any, path: str, namespaces: Any) -> Any:
    if path.startswith("/"):
        raise SyntaxError(
            "absolute paths are not supported by this subset")
    steps: Any = []
    current_step = ""
    brace_depth = 0
    for ch in path:
        if ch == "{":
            brace_depth += 1
        elif ch == "}":
            brace_depth -= 1
        if ch == "/" and brace_depth == 0:
            if current_step:
                steps.append(current_step)
            current_step = ""
        else:
            current_step += ch
    if current_step:
        steps.append(current_step)
    descendant_first = path.startswith(".//")
    if steps and steps[0] == ".":
        steps = steps[1:]
    current: Any = [root]
    for index, step in enumerate(steps):
        descendant = descendant_first and index == 0
        if step == "..":
            raise SyntaxError(
                "parent axis is not supported by this subset")
        matched: Any = []
        for element in current:
            if descendant:
                candidates = []
                for node in element.iter():
                    if node is not element:
                        candidates.append(node)
            else:
                candidates = list(element._children)
            step_matched = [c for c in candidates
                            if _match_step(c, step, namespaces)]
            # Positional predicates apply per parent.
            if "[" in step and step.endswith("]"):
                predicate = step[step.index("[") + 1:-1]
                if predicate.isdigit():
                    position = int(predicate) - 1
                    step_matched = step_matched[position:position + 1] \
                        if 0 <= position < len(step_matched) else []
                elif predicate == "last()":
                    step_matched = step_matched[-1:] \
                        if step_matched else []
            matched.extend(step_matched)
        current = matched
        descendant_first = False
        if path.startswith(".//") and index == 0:
            pass
    # ".//" between steps: re-split handling for a//b
    if "//" in path and "{" not in path and not path.startswith(".//"):
        parts = path.split("//")
        current = [root]
        for part_index, part in enumerate(parts):
            if part_index == 0:
                current = _find_path(root, part, namespaces) \
                    if part else [root]
            else:
                collected: Any = []
                for element in current:
                    collected.extend(
                        _find_path(element, ".//" + part,
                                   namespaces))
                current = collected
    return current


_ENTITIES = {
    "amp": "&", "lt": "<", "gt": ">", "apos": "'", "quot": '"',
}
_ENTITY_RE = re.compile(r"&(#x[0-9a-fA-F]+|#\d+|[A-Za-z]+);")


def _error_at(text: str, pos: int,
              message: str) -> ParseError:
    before = text[:pos]
    line = before.count("\n") + 1
    last_newline = before.rfind("\n")
    column = pos - last_newline - 1
    return ParseError(message + ": line " + str(line)
                      + ", column " + str(column))


def _unescape(text: str, full: str = "",
              offset: int = 0) -> str:
    if "&" not in text:
        return text
    parts: Any = []
    pos = 0
    while True:
        amp = text.find("&", int(pos))
        if amp < 0:
            parts.append(text[pos:])
            break
        semi = text.find(";", int(amp) + 1)
        if semi < 0 or semi - amp > 12:
            raise ParseError("not well-formed (invalid token)")
        body = text[amp + 1:semi]
        parts.append(text[pos:amp])
        if body.startswith("#x"):
            parts.append(chr(int(body[2:], 16)))
        elif body.startswith("#"):
            parts.append(chr(int(body[1:])))
        elif body in _ENTITIES:
            parts.append(_ENTITIES[body])
        else:
            raise _error_at(full if full else text,
                            offset + amp, "undefined entity")
        pos = semi + 1
    return "".join(parts)


class TreeBuilder:
    def __init__(self, element_factory: Any = None,
                 comment_factory: Any = None,
                 pi_factory: Any = None,
                 insert_comments: bool = False,
                 insert_pis: bool = False):
        self._factory: Any = element_factory or Element
        self._comment_factory: Any = comment_factory
        self._pi_factory: Any = pi_factory
        self.insert_comments = insert_comments
        self.insert_pis = insert_pis
        self._stack: Any = []
        self._root: Any = None
        self._last: Any = None

    def start(self, tag: str, attrs: Any) -> Any:
        element = self._factory(tag, attrs)
        if self._stack:
            self._stack[-1].append(element)
        elif self._root is None:
            self._root = element
        self._stack.append(element)
        self._last = element
        return element

    def end(self, tag: str) -> Any:
        element = self._stack.pop()
        self._last = element
        return element

    def data(self, data: str) -> None:
        if not self._stack:
            return None
        current = self._stack[-1]
        if len(current._children) == 0:
            current.text = (current.text or "") + data
        else:
            last_child = current._children[-1]
            last_child.tail = (last_child.tail or "") + data

    def comment(self, text: str) -> Any:
        if self._comment_factory is not None:
            element = self._comment_factory(text)
        elif self.insert_comments:
            element = Comment(text)
        else:
            return None
        if self._stack:
            self._stack[-1].append(element)
        self._last = element
        return element

    def pi(self, target: str, text: Any = None) -> Any:
        if self._pi_factory is not None:
            element = self._pi_factory(target, text)
        elif self.insert_pis:
            element = ProcessingInstruction(target, text)
        else:
            return None
        if self._stack:
            self._stack[-1].append(element)
        self._last = element
        return element

    def close(self) -> Any:
        return self._root


class XMLParser:
    def __init__(self, *, target: Any = None,
                 encoding: Any = None):
        self._target: Any = target or TreeBuilder()
        self._buffer = ""

    def feed(self, data: Any) -> None:
        if isinstance(data, (bytes, bytearray)):
            data = bytes(data).decode("utf-8")
        self._buffer += data

    def close(self) -> Any:
        _parse_into(self._buffer, self._target)
        self._buffer = ""
        return self._target.close()

    def flush(self) -> None:
        return None


class XMLPullParser:
    def __init__(self, events: Any = None, *,
                 _parser: Any = None):
        raise NotImplementedError(
            "XMLPullParser is not available in the standalone "
            "pyaot runtime; use --ffi")


_NAME_RE = r"[^\s<>/=]+"
_START_TAG_RE = re.compile(
    r"<(" + _NAME_RE + r")((?:\s+" + _NAME_RE +
    r"\s*=\s*(?:\"[^\"]*\"|'[^']*'))*)\s*(/?)>", re.DOTALL)
_ATTR_RE = re.compile(
    r"(" + _NAME_RE + r")\s*=\s*(?:\"([^\"]*)\"|'([^']*)')")


def _parse_into(source: str, builder: Any) -> None:
    text: str = source
    pos = 0
    length = len(text)
    ns_stack: Any = [{}]
    open_tags: Any = []
    root_seen = False
    while pos < length:
        lt = text.find("<", int(pos))
        if lt < 0:
            data = text[pos:]
            if data.strip() and not open_tags:
                if root_seen:
                    raise ParseError(
                        "junk after document element")
                raise _error_at(text, pos, "syntax error")
            if open_tags:
                builder.data(_unescape(data, text, pos))
            break
        if lt > pos:
            data = text[pos:lt]
            if open_tags:
                builder.data(_unescape(data, text, pos))
            elif data.strip():
                raise _error_at(text, pos, "syntax error")
        if text.startswith("<!--", lt):
            end = text.find("-->", int(lt) + 4)
            if end < 0:
                raise ParseError("unclosed comment")
            builder.comment(text[lt + 4:end])
            pos = end + 3
        elif text.startswith("<![CDATA[", lt):
            end = text.find("]]>", int(lt) + 9)
            if end < 0:
                raise ParseError("unclosed CDATA section")
            if open_tags:
                builder.data(text[lt + 9:end])
            pos = end + 3
        elif text.startswith("<!", lt):
            # DOCTYPE or other declaration: skip, honoring an
            # internal subset in brackets.
            depth = 0
            cursor = lt + 2
            while cursor < length:
                ch = text[cursor]
                if ch == "[":
                    depth += 1
                elif ch == "]":
                    depth -= 1
                elif ch == ">" and depth <= 0:
                    break
                cursor += 1
            if cursor >= length:
                raise ParseError("unclosed declaration")
            pos = cursor + 1
        elif text.startswith("<?", lt):
            end = text.find("?>", int(lt) + 2)
            if end < 0:
                raise ParseError(
                    "unclosed processing instruction")
            body = text[lt + 2:end].strip()
            parts = body.split(None, 1)
            target = parts[0] if parts else ""
            if target.lower() != "xml":
                builder.pi(target,
                           parts[1] if len(parts) > 1 else None)
            pos = end + 2
        elif text.startswith("</", lt):
            end = text.find(">", int(lt) + 2)
            if end < 0:
                raise ParseError("unclosed end tag")
            name = text[lt + 2:end].strip()
            if not open_tags or open_tags[-1] != name:
                raise _error_at(text, lt + 2, "mismatched tag")
            open_tags.pop()
            builder.end(_qualified(name, ns_stack))
            ns_stack.pop()
            pos = end + 1
        else:
            match = _START_TAG_RE.match(text, lt)
            if match is None:
                raise ParseError(
                    "not well-formed (invalid token)")
            name = match.group(1)
            attr_text = match.group(2)
            self_closing = match.group(3) == "/"
            if not open_tags:
                if root_seen:
                    raise ParseError(
                        "junk after document element")
                root_seen = True
            # Namespace declarations first.
            scope = dict(ns_stack[-1])
            raw_names: Any = []
            raw_values: Any = []
            for attr_match in _ATTR_RE.finditer(attr_text):
                attr_name = attr_match.group(1)
                attr_value = attr_match.group(2)
                if attr_value is None:
                    attr_value = attr_match.group(3)
                attr_value = _unescape(attr_value, text, lt)
                if attr_name == "xmlns":
                    scope[""] = attr_value
                elif attr_name.startswith("xmlns:"):
                    scope[attr_name[6:]] = attr_value
                else:
                    raw_names.append(attr_name)
                    raw_values.append(attr_value)
            attrs: Any = {}
            for raw_index in range(len(raw_names)):
                attrs[_qualified(raw_names[raw_index], [scope],
                                 attribute=True)] = \
                    raw_values[raw_index]
            tag = _qualified(name, [scope])
            builder.start(tag, attrs)
            if self_closing:
                builder.end(tag)
            else:
                open_tags.append(name)
                ns_stack.append(scope)
            pos = match.end()
    if open_tags:
        raise ParseError("no element found: unclosed tag "
                         + open_tags[-1])
    if not root_seen:
        raise ParseError("no element found: line 1, column 0")


def _split_qname(name: str, _unused: Any, _stack: Any) -> Any:
    if ":" in name:
        prefix, _sep, local = name.partition(":")
        return (prefix, local)
    return (None, name)


def _qualified(name: str, ns_stack: Any,
               attribute: bool = False) -> str:
    scope = ns_stack[-1] if ns_stack else {}
    if ":" in name:
        prefix, _sep, local = name.partition(":")
        if prefix == "xml":
            return "{http://www.w3.org/XML/1998/namespace}" + local
        uri = scope.get(prefix)
        if uri is None:
            raise ParseError("unbound prefix: " + prefix)
        return "{" + uri + "}" + local
    if not attribute:
        uri = scope.get("")
        if uri:
            return "{" + uri + "}" + name
    return name


def fromstring(text: Any, parser: Any = None) -> Any:
    if isinstance(text, (bytes, bytearray)):
        text = bytes(text).decode("utf-8")
    if parser is None:
        parser = XMLParser()
    parser.feed(text)
    return parser.close()


XML = fromstring


def fromstringlist(sequence: Any, parser: Any = None) -> Any:
    return fromstring("".join(sequence), parser)


def parse(source: Any, parser: Any = None) -> Any:
    if hasattr(source, "read"):
        text = source.read()
    else:
        with open(source, "rb") as handle:
            text = handle.read()
    root = fromstring(text, parser)
    return ElementTree(root)


def iterparse(source: Any, events: Any = None,
              parser: Any = None) -> Any:
    tree = parse(source, parser)
    root = tree.getroot()
    wanted = events or ("end",)
    for element in root.iter():
        if "start" in wanted:
            yield ("start", element)
        if "end" in wanted:
            yield ("end", element)


class ElementTree:
    def __init__(self, element: Any = None, file: Any = None):
        self._root: Any = element
        if file is not None:
            self.parse(file)

    def getroot(self) -> Any:
        return self._root

    def _setroot(self, element: Any) -> None:
        self._root = element

    def parse(self, source: Any, parser: Any = None) -> Any:
        tree = parse(source, parser)
        self._root = tree.getroot()
        return self._root

    def write(self, file_or_filename: Any,
              encoding: Any = None, xml_declaration: Any = None,
              default_namespace: Any = None,
              method: str = "xml",
              short_empty_elements: bool = True) -> None:
        data = tostring(self._root, encoding=encoding,
                        xml_declaration=xml_declaration,
                        default_namespace=default_namespace,
                        method=method,
                        short_empty_elements=short_empty_elements)
        if hasattr(file_or_filename, "write"):
            file_or_filename.write(data)
        else:
            mode = "wb" if isinstance(data, bytes) else "w"
            with open(file_or_filename, mode) as handle:
                handle.write(data)

    def find(self, path: str, namespaces: Any = None) -> Any:
        return self._root.find(path, namespaces)

    def findall(self, path: str, namespaces: Any = None) -> Any:
        return self._root.findall(path, namespaces)

    def findtext(self, path: str, default: Any = None,
                 namespaces: Any = None) -> Any:
        return self._root.findtext(path, default, namespaces)

    def iterfind(self, path: str,
                 namespaces: Any = None) -> Any:
        return self._root.iterfind(path, namespaces)

    def iter(self, tag: Any = None) -> Any:
        return self._root.iter(tag)


def _escape_text(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;") \
        .replace(">", "&gt;")


def _escape_attr(text: str) -> str:
    return _escape_text(text).replace('"', "&quot;") \
        .replace("\n", "&#10;").replace("\r", "&#13;") \
        .replace("\t", "&#09;")


def _collect_namespaces(element: Any, found: Any) -> None:
    for name in [element.tag] + list(element.attrib.keys()):
        if isinstance(name, str) and name.startswith("{"):
            uri, _local = _split_tag(name)
            if uri not in found:
                found.append(uri)
    for child in element._children:
        _collect_namespaces(child, found)


def tostring(element: Any, encoding: Any = None,
             method: str = "xml", *,
             xml_declaration: Any = None,
             default_namespace: Any = None,
             short_empty_elements: bool = True) -> Any:
    if method == "text":
        text = "".join(element.itertext())
        if encoding is None or encoding == "unicode":
            return text
        return text.encode(encoding)
    if method not in ("xml", "html"):
        raise ValueError("unknown method " + repr(method))
    namespaces: Any = []
    _collect_namespaces(element, namespaces)
    prefixes: Any = {}
    declarations: Any = []
    counter = 0
    for uri in namespaces:
        if default_namespace is not None and \
                uri == default_namespace:
            prefixes[uri] = ""
            declarations.append('xmlns="' + _escape_attr(uri)
                                + '"')
        elif uri in _namespace_map:
            prefix = _namespace_map[uri]
            prefixes[uri] = prefix
            declarations.append("xmlns:" + prefix + '="'
                                + _escape_attr(uri) + '"')
        else:
            prefix = "ns" + str(counter)
            counter += 1
            prefixes[uri] = prefix
            declarations.append("xmlns:" + prefix + '="'
                                + _escape_attr(uri) + '"')
    parts: Any = []
    _serialize(element, parts, prefixes, method,
               short_empty_elements, declarations)
    text = "".join(parts)
    if xml_declaration or (xml_declaration is None and
                           encoding not in (None, "unicode",
                                            "us-ascii")):
        decl_encoding = encoding if encoding not in (
            None, "unicode") else "utf-8"
        text = "<?xml version='1.0' encoding='" \
            + decl_encoding + "'?>\n" + text
    if encoding is None or encoding == "unicode":
        return text
    return text.encode(encoding)


def _qualified_name(name: Any, prefixes: Any) -> str:
    if not isinstance(name, str):
        return str(name)
    if name.startswith("{"):
        uri, local = _split_tag(name)
        prefix = prefixes.get(uri, "")
        if prefix:
            return prefix + ":" + local
        return local
    return name


def _serialize(element: Any, parts: Any, prefixes: Any,
               method: str, short_empty: bool,
               declarations: Any = None) -> None:
    if element.tag is Comment:
        parts.append("<!--" + (element.text or "") + "-->")
        if element.tail:
            parts.append(_escape_text(element.tail))
        return None
    if element.tag is ProcessingInstruction:
        parts.append("<?" + (element.text or "") + "?>")
        if element.tail:
            parts.append(_escape_text(element.tail))
        return None
    tag = _qualified_name(element.tag, prefixes)
    parts.append("<" + tag)
    if declarations:
        for declaration in declarations:
            parts.append(" " + declaration)
    for key in element.attrib:
        parts.append(" " + _qualified_name(key, prefixes)
                     + '="' + _escape_attr(
                         str(element.attrib[key])) + '"')
    children = element._children
    if not children and not element.text:
        if method == "html" or not short_empty:
            parts.append("></" + tag + ">")
        else:
            parts.append(" />")
    else:
        parts.append(">")
        if element.text:
            parts.append(_escape_text(element.text))
        for child in children:
            _serialize(child, parts, prefixes, method,
                       short_empty)
        parts.append("</" + tag + ">")
    if element.tail:
        parts.append(_escape_text(element.tail))


def tostringlist(element: Any, encoding: Any = None,
                 method: str = "xml", **kwargs: dict[str, Any]) -> Any:
    return [tostring(element, encoding, method, **kwargs)]


def dump(element: Any) -> None:
    import sys
    sys.stdout.write(tostring(element, encoding="unicode"))
    sys.stdout.write("\n")


def indent(tree: Any, space: str = "  ",
           level: int = 0) -> None:
    root = tree.getroot() if isinstance(tree, ElementTree) \
        else tree
    _indent(root, space, level)


def _indent(element: Any, space: str, level: int) -> None:
    children = element._children
    if not children:
        return None
    if not element.text or not element.text.strip():
        element.text = "\n" + space * (level + 1)
    for index, child in enumerate(children):
        _indent(child, space, level + 1)
        if not child.tail or not child.tail.strip():
            if index == len(children) - 1:
                child.tail = "\n" + space * level
            else:
                child.tail = "\n" + space * (level + 1)


def canonicalize(xml_data: Any = None, *, out: Any = None,
                 from_file: Any = None, **kwargs: dict[str, Any]) -> Any:
    raise NotImplementedError(
        "canonicalize is not available in the standalone "
        "pyaot runtime; use --ffi")
'''

_FNMATCH = r'''
# fnmatch subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  fnmatch/fnmatchcase/
# filter/translate with CPython pattern semantics (* ? [seq]
# [!seq]), case-normalized via os.path.normcase.
import os
import re
from typing import Any

__all__ = ["fnmatch", "fnmatchcase", "filter", "translate"]


def translate(pat: str) -> str:
    i = 0
    n = len(pat)
    res = ""
    while i < n:
        c = pat[i]
        i += 1
        if c == "*":
            if i < n and pat[i] == "*":
                # collapse consecutive stars (pathlib-style ** is
                # not special in fnmatch)
                while i < n and pat[i] == "*":
                    i += 1
            res += ".*"
        elif c == "?":
            res += "."
        elif c == "[":
            j = i
            if j < n and pat[j] == "!":
                j += 1
            if j < n and pat[j] == "]":
                j += 1
            while j < n and pat[j] != "]":
                j += 1
            if j >= n:
                res += "\\["
            else:
                stuff = pat[i:j].replace("\\", "\\\\")
                i = j + 1
                if stuff[0] == "!":
                    stuff = "^" + stuff[1:]
                elif stuff[0] == "^":
                    stuff = "\\" + stuff
                res += "[" + stuff + "]"
        else:
            res += re.escape(c)
    return "(?s:" + res + ")\\Z"


def fnmatchcase(name: str, pat: str) -> bool:
    return re.match(translate(pat), name) is not None


def fnmatch(name: str, pat: str) -> bool:
    # os.path.normcase is the identity on POSIX.
    return fnmatchcase(name, pat)


def filter(names: list[str], pat: str) -> list[str]:
    result: list[str] = []
    translated = translate(pat)
    for name in names:
        if re.match(translated, name) is not None:
            result.append(name)
    return result
'''

_POSIXPATH = r'''
# posixpath subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  POSIX path string
# operations; abspath/realpath use os.getcwd/os.path where the
# filesystem is involved.
import os
from typing import Any

__all__ = ["basename", "dirname", "join", "split", "splitext",
           "normpath", "abspath", "isabs", "exists", "isdir",
           "isfile", "expanduser", "expandvars", "normcase",
           "commonpath", "relpath", "sep", "altsep", "curdir",
           "pardir", "extsep", "pathsep", "defpath", "devnull"]

sep = "/"
altsep = None
curdir = "."
pardir = ".."
extsep = "."
pathsep = ":"
defpath = "/bin:/usr/bin"
devnull = "/dev/null"


def normcase(s: str) -> str:
    return s


def isabs(s: str) -> bool:
    return s.startswith("/")


def join(a: str, *p: Any) -> str:
    result = a
    for part in p:
        part_text: str = str(part)
        if part_text.startswith("/"):
            result = part_text
        elif not result or result.endswith("/"):
            result += part_text
        else:
            result += "/" + part_text
    return result


def split(p: str) -> Any:
    index = p.rfind("/") + 1
    head = p[:index]
    tail = p[index:]
    if head and head != "/" * len(head):
        head = head.rstrip("/")
    return (head, tail)


def basename(p: str) -> str:
    return split(p)[1]


def dirname(p: str) -> str:
    return split(p)[0]


def splitext(p: str) -> Any:
    index = p.rfind(".")
    slash = p.rfind("/")
    if index > slash:
        # leading dots in the final component are not extensions
        start = slash + 1
        while start < index and p[start] == ".":
            start += 1
        if start < index:
            return (p[:index], p[index:])
    return (p, "")


def normpath(path: str) -> str:
    if not path:
        return "."
    initial_slashes = path.startswith("/")
    if initial_slashes and path.startswith("//") \
            and not path.startswith("///"):
        initial_slashes = 2
    parts: Any = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if parts and parts[-1] != "..":
                parts.pop()
            elif not initial_slashes:
                parts.append(part)
        else:
            parts.append(part)
    result = "/".join(parts)
    if initial_slashes:
        result = "/" * int(initial_slashes) + result
    return result if result else "."


def abspath(path: str) -> str:
    if not isabs(path):
        path = join(os.getcwd(), path)
    return normpath(path)


def exists(path: str) -> bool:
    return os.path.exists(path)


def isdir(path: str) -> bool:
    return os.path.isdir(path)


def isfile(path: str) -> bool:
    return os.path.isfile(path)


def expanduser(path: str) -> str:
    if path.startswith("~"):
        home = os.environ.get("HOME", "")
        if home:
            return home + path[1:]
    return path


def expandvars(path: str) -> str:
    return os.path.expandvars(path)


def commonpath(paths: Any) -> str:
    split_paths: Any = []
    for path in paths:
        split_paths.append(abspath(str(path)).split("/"))
    common: Any = []
    index = 0
    while True:
        part = None
        for split_path in split_paths:
            if index >= len(split_path):
                part = None
                break
            if part is None:
                part = split_path[index]
            elif split_path[index] != part:
                part = None
                break
        if part is None:
            break
        common.append(part)
        index += 1
    result = "/".join(common)
    return result if result else "/"


def relpath(path: str, start: str = ".") -> str:
    return os.path.relpath(path, start)
'''


_ZLIB = r'''
# zlib subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# Real DEFLATE (RFC 1951) via the native _pyaot_zlib layer:
# own inflate/deflate in the C prelude, no libz dependency.
# compress/decompress, compressobj/decompressobj (copy, flush
# modes, zdict, strategies), crc32/adler32, zlib/raw/gzip/auto
# wbits.  Limits: compressobj buffers input and emits on flush
# (compress() returns b""); Z_PARTIAL_FLUSH/Z_BLOCK/Z_TREES are
# approximated by Z_SYNC_FLUSH; decompressobj re-inflates its
# buffered input on each call (chunked feeding of very large
# streams is quadratic) and unconsumed_tail is an identity
# marker for the standard drain loop, not the exact remaining
# input bytes.
from typing import Any

import _pyaot_zlib

__all__ = ["compress", "decompress", "compressobj",
           "decompressobj", "crc32", "adler32", "error",
           "ZLIB_VERSION", "ZLIB_RUNTIME_VERSION"]

ZLIB_VERSION = "1.0-pyaot"
ZLIB_RUNTIME_VERSION = "1.0-pyaot"
DEFLATED = 8
DEF_BUF_SIZE = 16384
DEF_MEM_LEVEL = 8
MAX_WBITS = 15
Z_NO_FLUSH = 0
Z_PARTIAL_FLUSH = 1
Z_SYNC_FLUSH = 2
Z_FULL_FLUSH = 3
Z_FINISH = 4
Z_BLOCK = 5
Z_TREES = 6
Z_DEFAULT_COMPRESSION = -1
Z_BEST_SPEED = 1
Z_BEST_COMPRESSION = 9
Z_DEFAULT_STRATEGY = 0
Z_FILTERED = 1
Z_HUFFMAN_ONLY = 2
Z_RLE = 3
Z_FIXED = 4


class error(Exception):
    pass


def _as_bytes(data: Any) -> bytes:
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    raise TypeError(
        "a bytes-like object is required, not '"
        + type(data).__name__ + "'")


def _wbits_kind(wbits: int, compressing: bool = False) -> Any:
    # returns (kind, window_bits) or None when invalid;
    # kind: 0 raw, 1 zlib, 2 gzip, 3 auto.  Compression rejects
    # wbits=-8, gzip 24, and auto, matching CPython.
    if compressing:
        if -15 <= wbits <= -9:
            return (0, -wbits)
        if 8 <= wbits <= 15:
            return (1, max(9, wbits))
        if 25 <= wbits <= 31:
            return (2, wbits - 16)
        return None
    if -15 <= wbits <= -8:
        return (0, max(9, -wbits))
    if 8 <= wbits <= 15:
        return (1, max(9, wbits))
    if 24 <= wbits <= 31:
        return (2, max(9, wbits - 16))
    if wbits == 32:
        return (3, 15)
    if 40 <= wbits <= 47:
        return (3, max(9, wbits - 32))
    return None


def _zlib_header(level: int, winbits: int, zdict: bytes) -> bytes:
    cmf = ((winbits - 8) << 4) | 8
    if level == 9:
        flevel = 3
    elif level < 2:
        flevel = 0
    elif level < 6:
        flevel = 1
    else:
        flevel = 2
    flg = flevel << 6
    if zdict:
        flg |= 0x20
    flg += 31 - ((cmf * 256 + flg) % 31)
    header = bytes([cmf, flg])
    if zdict:
        dictid = _pyaot_zlib.adler32(zdict, 1)
        header += dictid.to_bytes(4, "big")
    return header


def _gzip_header(level: int) -> bytes:
    if level == 9:
        xfl = 2
    elif level == 1:
        xfl = 4
    else:
        xfl = 0
    return bytes([0x1F, 0x8B, 8, 0, 0, 0, 0, 0, xfl, 3])


def _gzip_trailer(crc: int, isize: int) -> bytes:
    return (crc & 0xFFFFFFFF).to_bytes(4, "little") + \
        (isize & 0xFFFFFFFF).to_bytes(4, "little")


def _parse_gzip_header(data: bytes) -> int:
    # header length, -1 = need more input, -2 = bad header
    if len(data) < 10:
        return -1
    if data[0] != 0x1F or data[1] != 0x8B or data[2] != 8:
        return -2
    flg = data[3]
    pos = 10
    if flg & 0x04:  # FEXTRA
        if len(data) < pos + 2:
            return -1
        xlen = data[pos] | (data[pos + 1] << 8)
        pos += 2 + xlen
        if len(data) < pos:
            return -1
    if flg & 0x08:  # FNAME
        end = data.find(b"\x00", pos)
        if end < 0:
            return -1
        pos = end + 1
    if flg & 0x10:  # FCOMMENT
        end = data.find(b"\x00", pos)
        if end < 0:
            return -1
        pos = end + 1
    if flg & 0x02:  # FHCRC
        if len(data) < pos + 2:
            return -1
        pos += 2
    return pos


def compress(data: Any, level: int = -1,
             wbits: int = MAX_WBITS) -> bytes:
    raw_data = _as_bytes(data)
    kind_info = _wbits_kind(wbits, True)
    if level < -1 or level > 9 or kind_info is None \
            or kind_info[0] == 3:
        raise error("Bad compression level")
    kind = kind_info[0]
    winbits = kind_info[1]
    eff_level = 6 if level < 0 else level
    raw = _pyaot_zlib.deflate(raw_data, eff_level, 0, winbits,
                              b"", 1)
    if kind == 0:
        return raw
    if kind == 1:
        return _zlib_header(eff_level, winbits, b"") + raw + \
            _pyaot_zlib.adler32(raw_data, 1).to_bytes(4, "big")
    return _gzip_header(eff_level) + raw + _gzip_trailer(
        _pyaot_zlib.crc32(raw_data, 0), len(raw_data))


def _inflate_checked(data: bytes, wbits: int,
                     zdict: bytes) -> tuple[bytes, int]:
    out, consumed, status, errmsg = _pyaot_zlib.inflate(
        data, wbits, zdict)
    if status == 2:
        raise error(errmsg)
    if status == 1:
        raise error(
            "Error -5 while decompressing data: "
            "incomplete or truncated stream")
    return (out, consumed)


def _decompress_gzip(data: bytes,
                     zdict: bytes) -> tuple[bytes, int]:
    header_len = _parse_gzip_header(data)
    if header_len == -2:
        raise error(
            "Error -3 while decompressing data: "
            "incorrect header check")
    if header_len < 0:
        raise error(
            "Error -5 while decompressing data: "
            "incomplete or truncated stream")
    out, consumed = _inflate_checked(
        data[header_len:], -15, zdict)
    trailer = header_len + consumed
    if len(data) - trailer < 8:
        raise error(
            "Error -5 while decompressing data: "
            "incomplete or truncated stream")
    crc = int.from_bytes(data[trailer:trailer + 4], "little")
    isize = int.from_bytes(data[trailer + 4:trailer + 8],
                           "little")
    if crc != _pyaot_zlib.crc32(out, 0) \
            or isize != (len(out) & 0xFFFFFFFF):
        raise error(
            "Error -3 while decompressing data: "
            "incorrect data check")
    return (out, trailer + 8)


def decompress(data: Any, wbits: int = MAX_WBITS,
               bufsize: int = DEF_BUF_SIZE) -> bytes:
    raw_data = _as_bytes(data)
    kind_info = _wbits_kind(wbits)
    if kind_info is None:
        raise error(
            "Error -2 while preparing to decompress data: "
            "inconsistent stream state")
    kind = kind_info[0]
    if kind == 3:
        if len(raw_data) >= 2 and raw_data[0] == 0x1F \
                and raw_data[1] == 0x8B:
            kind = 2
        else:
            kind = 1
    if kind == 2:
        out, _used = _decompress_gzip(raw_data, b"")
        return out
    out, _used = _inflate_checked(raw_data, wbits, b"")
    return out


class compressobj:
    def __init__(self, level: int = -1, method: int = DEFLATED,
                 wbits: int = MAX_WBITS,
                 memLevel: int = DEF_MEM_LEVEL, strategy: int = 0,
                 zdict: Any = None):
        kind_info = _wbits_kind(wbits, True)
        if level < -1 or level > 9 or method != DEFLATED \
                or memLevel < 1 or memLevel > 9 \
                or strategy < 0 or strategy > 4 \
                or kind_info is None or kind_info[0] == 3:
            raise ValueError("Invalid initialization option")
        self._level = 6 if level < 0 else level
        self._strategy = strategy
        self._kind = kind_info[0]
        self._winbits = kind_info[1]
        self._zdict = _as_bytes(zdict) if zdict else b""
        self._buf = bytearray()
        self._started = False
        self._finished = False
        self._adler = 1
        self._crc = 0
        self._isize = 0

    def compress(self, data: Any) -> bytes:
        if self._finished:
            raise error(
                "Error -2 while compressing data: "
                "inconsistent stream state")
        self._buf += _as_bytes(data)
        return b""

    def _header(self) -> bytes:
        if self._started:
            return b""
        self._started = True
        if self._kind == 1:
            return _zlib_header(self._level, self._winbits,
                                self._zdict)
        if self._kind == 2:
            return _gzip_header(self._level)
        return b""

    def flush(self, mode: int = Z_FINISH) -> bytes:
        if self._finished or mode < 0 or mode > 6:
            raise error(
                "Error -2 while flushing: inconsistent stream state")
        if mode == Z_NO_FLUSH:
            return b""
        data = bytes(self._buf)
        self._buf = bytearray()
        self._adler = _pyaot_zlib.adler32(data, self._adler)
        self._crc = _pyaot_zlib.crc32(data, self._crc)
        self._isize += len(data)
        zdict = self._zdict if not self._started else b""
        out = self._header()
        if mode == Z_FINISH:
            out += _pyaot_zlib.deflate(
                data, self._level, self._strategy,
                self._winbits, zdict, 1)
            if self._kind == 1:
                out += self._adler.to_bytes(4, "big")
            elif self._kind == 2:
                out += _gzip_trailer(self._crc, self._isize)
            self._finished = True
        else:
            # Z_SYNC_FLUSH / Z_FULL_FLUSH exactly (segments are
            # independent); Z_PARTIAL_FLUSH / Z_BLOCK / Z_TREES
            # approximated by a sync flush.
            out += _pyaot_zlib.deflate(
                data, self._level, self._strategy,
                self._winbits, zdict, 0)
        return out

    def copy(self) -> Any:
        other = compressobj(self._level, DEFLATED,
                            self._wbits_value(), DEF_MEM_LEVEL,
                            self._strategy, self._zdict)
        other._buf = bytearray(self._buf)
        other._started = self._started
        other._finished = self._finished
        other._adler = self._adler
        other._crc = self._crc
        other._isize = self._isize
        return other

    def _wbits_value(self) -> int:
        if self._kind == 0:
            return -self._winbits
        if self._kind == 2:
            return self._winbits + 16
        return self._winbits


class decompressobj:
    def __init__(self, wbits: int = MAX_WBITS,
                 zdict: Any = b""):
        kind_info = _wbits_kind(wbits)
        if kind_info is None:
            raise ValueError("Invalid initialization option")
        self._wbits = wbits
        self._kind = kind_info[0]
        self._zdict = _as_bytes(zdict) if zdict else b""
        self._in = bytearray()
        self._pending = bytearray()
        self._produced = 0
        self.eof = False
        self.unused_data = b""
        self.unconsumed_tail = b""

    def _process(self) -> None:
        if self.eof:
            return
        data = bytes(self._in)
        kind = self._kind
        if kind == 3:
            if len(data) < 2:
                return
            kind = 2 if data[0] == 0x1F and data[1] == 0x8B else 1
            self._kind = kind
        if kind == 2:
            header_len = _parse_gzip_header(data)
            if header_len == -2:
                raise error(
                    "Error -3 while decompressing data: "
                    "incorrect header check")
            if header_len < 0:
                return
            out, consumed, status, errmsg = _pyaot_zlib.inflate(
                data[header_len:], -15, self._zdict)
            if status == 2:
                raise error(errmsg)
            if len(out) > self._produced:
                self._pending += out[self._produced:]
                self._produced = len(out)
            if status == 0:
                trailer = header_len + consumed
                if len(data) - trailer >= 8:
                    crc = int.from_bytes(
                        data[trailer:trailer + 4], "little")
                    isize = int.from_bytes(
                        data[trailer + 4:trailer + 8], "little")
                    if crc != _pyaot_zlib.crc32(out, 0) \
                            or isize != (len(out) & 0xFFFFFFFF):
                        raise error(
                            "Error -3 while decompressing data: "
                            "incorrect data check")
                    self.eof = True
                    self.unused_data = data[trailer + 8:]
            return
        out, consumed, status, errmsg = _pyaot_zlib.inflate(
            data, self._wbits, self._zdict)
        if status == 2:
            raise error(errmsg)
        if len(out) > self._produced:
            self._pending += out[self._produced:]
            self._produced = len(out)
        if status == 0:
            self.eof = True
            self.unused_data = data[consumed:]

    def decompress(self, data: Any,
                   max_length: int = 0) -> bytes:
        if max_length < 0:
            raise ValueError("max_length must be non-negative")
        if data is self.unconsumed_tail and self.unconsumed_tail:
            raw = b""
        else:
            raw = _as_bytes(data)
        if raw:
            if self.eof:
                self.unused_data += raw
            else:
                self._in += raw
                self._process()
        if max_length and len(self._pending) > max_length:
            out = bytes(self._pending[:max_length])
            self._pending = self._pending[max_length:]
            # Identity marker for the standard drain loop
            # decompress(unconsumed_tail, max_length).
            self.unconsumed_tail = bytes(self._in)
            return out
        out = bytes(self._pending)
        self._pending = bytearray()
        self.unconsumed_tail = b""
        return out

    def flush(self, length: int = 0) -> bytes:
        self._process()
        if length > 0 and len(self._pending) > length:
            out = bytes(self._pending[:length])
            self._pending = self._pending[length:]
            return out
        out = bytes(self._pending)
        self._pending = bytearray()
        self.unconsumed_tail = b""
        return out

    def copy(self) -> Any:
        other = decompressobj(self._wbits, self._zdict)
        other._kind = self._kind
        other._in = bytearray(self._in)
        other._pending = bytearray(self._pending)
        other._produced = self._produced
        other.eof = self.eof
        other.unused_data = self.unused_data
        return other


def crc32(data: Any, value: int = 0) -> int:
    return _pyaot_zlib.crc32(_as_bytes(data), value)


def adler32(data: Any, value: int = 1) -> int:
    return _pyaot_zlib.adler32(_as_bytes(data), value)
'''

_GZIP = r'''
# gzip subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# GzipFile/compress/decompress/open over the zlib shim (own
# DEFLATE).  Multi-member reading, FEXTRA/FNAME/FCOMMENT/FHCRC
# headers, CRC/ISIZE verification, text mode via a small wrapper.
# Limits: reading decompresses the whole stream into memory on
# first read (seek/tell are then exact); writing buffers until
# flush/close or 64 KiB.
import os
import time
import zlib
from typing import Any

__all__ = ["open", "compress", "decompress", "GzipFile",
           "BadGzipFile"]



class BadGzipFile(OSError):
    pass


def _xfl(level: int) -> int:
    if level == 9:
        return 2
    if level == 1:
        return 4
    return 0


def _header(filename: str, level: int, mtime: int,
            os_byte: int) -> bytes:
    if filename:
        name = os.path.basename(filename)
        if name.endswith(".gz"):
            name = name[:-3]
        # Header names are latin-1 in CPython; non-latin-1
        # characters are dropped there too (errors="replace"
        # is not used; encode with latin-1 fallback below).
        encoded = bytearray()
        for ch in name:
            code = ord(ch)
            encoded.append(code if code < 256 else 63)
        return bytes([0x1F, 0x8B, 8, 8]) + \
            (mtime & 0xFFFFFFFF).to_bytes(4, "little") + \
            bytes([_xfl(level), os_byte]) + bytes(encoded) + b"\x00"
    return bytes([0x1F, 0x8B, 8, 0]) + \
        (mtime & 0xFFFFFFFF).to_bytes(4, "little") + \
        bytes([_xfl(level), os_byte])


def _check_level(level: int) -> None:
    if level < 0 or level > 9:
        raise zlib.error("Bad compression level")


def compress(data: Any, compresslevel: int = 9,
             mtime: Any = None) -> bytes:
    _check_level(compresslevel)
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(
            "a bytes-like object is required, not '"
            + type(data).__name__ + "'")
    raw_data = bytes(data)
    if mtime is None:
        mtime = int(time.time())
    obj = zlib.compressobj(compresslevel, zlib.DEFLATED, -15)
    body = obj.compress(raw_data)
    body += obj.flush()
    trailer = (zlib.crc32(raw_data) & 0xFFFFFFFF).to_bytes(
        4, "little") + \
        (len(raw_data) & 0xFFFFFFFF).to_bytes(4, "little")
    return _header("", compresslevel, int(mtime), 3) + body + \
        trailer


def _parse_header(data: bytes, pos: int) -> Any:
    # (header_end, filename) or raise BadGzipFile/EOFError
    if len(data) - pos >= 2 and (data[pos] != 0x1F
                                 or data[pos + 1] != 0x8B):
        raise BadGzipFile(
            "Not a gzipped file (" + repr(data[pos:pos + 2]) + ")")
    if len(data) - pos < 10:
        raise EOFError(
            "Compressed file ended before the end-of-stream "
            "marker was reached")
    if data[pos + 2] != 8:
        raise BadGzipFile(
            "Unknown compression method")
    flg = data[pos + 3]
    p = pos + 10
    if flg & 0x04:
        if len(data) < p + 2:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
        xlen = data[p] | (data[p + 1] << 8)
        p += 2 + xlen
        if len(data) < p:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
    filename = ""
    if flg & 0x08:
        end = data.find(b"\x00", p)
        if end < 0:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
        filename = data[p:end].decode("latin-1")
        p = end + 1
    if flg & 0x10:
        end = data.find(b"\x00", p)
        if end < 0:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
        p = end + 1
    if flg & 0x02:
        if len(data) < p + 2:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
        p += 2
    return (p, filename)


def _decompress_members(data: bytes) -> bytes:
    out = bytearray()
    pos = 0
    while pos < len(data):
        header_end, _name = _parse_header(data, pos)
        obj = zlib.decompressobj(-15)
        try:
            chunk = obj.decompress(data[header_end:])
        except zlib.error:
            raise BadGzipFile("Compressed file is corrupt")
        if not obj.eof:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
        trailer = len(data) - len(obj.unused_data)
        if len(data) - trailer < 8:
            raise EOFError(
                "Compressed file ended before the "
                "end-of-stream marker was reached")
        crc = int.from_bytes(data[trailer:trailer + 4], "little")
        isize = int.from_bytes(data[trailer + 4:trailer + 8],
                               "little")
        if crc != zlib.crc32(chunk):
            raise BadGzipFile("CRC check failed")
        if isize != (len(chunk) & 0xFFFFFFFF):
            raise BadGzipFile("Incorrect length of data produced")
        out += chunk
        pos = trailer + 8
    return bytes(out)


def decompress(data: Any) -> bytes:
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError(
            "a bytes-like object is required, not '"
            + type(data).__name__ + "'")
    return _decompress_members(bytes(data))


class _FdFile:
    """Minimal binary file over os.open (the module-level open()
    below shadows the builtin inside this shim)."""

    def __init__(self, filename: Any, mode: str):
        flags = {"rb": os.O_RDONLY,
                 "wb": os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
                 "ab": os.O_WRONLY | os.O_CREAT | os.O_APPEND,
                 "xb": os.O_WRONLY | os.O_CREAT | os.O_EXCL}[mode]
        self._fd = os.open(str(filename), flags, 0o666)
        self._mode = mode
        self._closed = False

    def read(self, size: int = -1) -> bytes:
        if size is None or size < 0:
            chunks = []
            while True:
                chunk = os.read(self._fd, 65536)
                if not chunk:
                    break
                chunks.append(chunk)
            return b"".join(chunks)
        return os.read(self._fd, size)

    def write(self, data: Any) -> int:
        return os.write(self._fd, bytes(data))

    def flush(self) -> None:
        pass

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            os.close(self._fd)

    @property
    def closed(self) -> bool:
        return self._closed


class GzipFile:
    def __init__(self, filename: Any = None, mode: Any = None,
                 compresslevel: int = 9, fileobj: Any = None,
                 mtime: Any = None):
        _check_level(compresslevel)
        if mode is None:
            mode = "rb"
        if mode in ("r", "rb"):
            self._mode = "rb"
        elif mode in ("w", "wb"):
            self._mode = "wb"
        elif mode in ("a", "ab"):
            self._mode = "ab"
        elif mode in ("x", "xb"):
            self._mode = "xb"
        else:
            raise ValueError("Invalid mode: " + repr(mode))
        self.compresslevel = compresslevel
        self._closed = False
        self._myfileobj = None
        if fileobj is None:
            if filename is None:
                raise TypeError(
                    "filename must be given if fileobj is None")
            fileobj = _FdFile(filename, self._mode)
            self._myfileobj = fileobj
            self.name = filename
        else:
            self.name = filename if filename is not None else ""
        self._fileobj = fileobj
        self._pos = 0
        self._buffer = bytearray()
        self._data = None
        self._crc = 0
        self._isize = 0
        self._compressor = None
        if self._mode != "rb":
            if mtime is None:
                mtime = int(time.time())
            self._fileobj.write(_header(
                self.name if isinstance(self.name, str) else "",
                compresslevel, int(mtime), 255))
            self._compressor = zlib.compressobj(
                compresslevel, zlib.DEFLATED, -15)

    @property
    def closed(self) -> bool:
        return self._closed

    def _check_open(self) -> None:
        if self._closed:
            raise ValueError("I/O operation on closed file")

    def readable(self) -> bool:
        return self._mode == "rb"

    def writable(self) -> bool:
        return self._mode != "rb"

    def seekable(self) -> bool:
        return True

    def _load(self) -> None:
        if self._data is None:
            raw = self._fileobj.read()
            if raw is None:
                raw = b""
            self._data = _decompress_members(bytes(raw))

    def read(self, size: int = -1) -> bytes:
        self._check_open()
        if self._mode != "rb":
            raise OSError("read() on write-only GzipFile")
        self._load()
        if size is None or size < 0:
            size = len(self._data) - self._pos
        chunk = self._data[self._pos:self._pos + size]
        self._pos += len(chunk)
        return chunk

    def readline(self, size: int = -1) -> bytes:
        self._check_open()
        if self._mode != "rb":
            raise OSError("readline() on write-only GzipFile")
        self._load()
        if self._pos >= len(self._data):
            return b""
        end = self._data.find(b"\n", self._pos)
        end = len(self._data) if end < 0 else end + 1
        if size is not None and size >= 0 and end - self._pos > size:
            end = self._pos + size
        chunk = self._data[self._pos:end]
        self._pos = end
        return chunk

    def readlines(self, hint: int = -1) -> Any:
        lines = []
        total = 0
        while True:
            line = self.readline()
            if not line:
                break
            lines.append(line)
            total += len(line)
            if hint is not None and hint > 0 and total >= hint:
                break
        return lines

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> bytes:
        line = self.readline()
        if not line:
            raise StopIteration
        return line

    def write(self, data: Any) -> int:
        self._check_open()
        if self._mode == "rb":
            raise OSError("write() on read-only GzipFile")
        if isinstance(data, str):
            raise TypeError(
                "a bytes-like object is required, not 'str'")
        raw = bytes(data)
        self._buffer += raw
        self._crc = zlib.crc32(raw, self._crc)
        self._isize += len(raw)
        self._pos += len(raw)
        if len(self._buffer) >= 65536:
            self._flush_buffer(zlib.Z_SYNC_FLUSH)
        return len(raw)

    def writelines(self, lines: Any) -> None:
        for line in lines:
            self.write(line)

    def _flush_buffer(self, mode: int) -> None:
        data = bytes(self._buffer)
        self._buffer = bytearray()
        out = self._compressor.compress(data)
        out += self._compressor.flush(mode)
        if out:
            self._fileobj.write(out)

    def flush(self, zlib_mode: int = zlib.Z_SYNC_FLUSH) -> None:
        self._check_open()
        if self._mode != "rb":
            self._flush_buffer(zlib_mode)
        if hasattr(self._fileobj, "flush"):
            self._fileobj.flush()

    def seek(self, offset: int, whence: int = 0) -> int:
        self._check_open()
        if self._mode == "rb":
            self._load()
            if whence == 0:
                pos = offset
            elif whence == 1:
                pos = self._pos + offset
            elif whence == 2:
                pos = len(self._data) + offset
            else:
                raise ValueError("invalid whence")
            if pos < 0:
                raise OSError("negative seek position")
            old = self._pos
            self._pos = pos
            return pos
        if whence != 0:
            raise OSError(
                "seek() in write mode only supports SEEK_SET")
        if offset < self._pos:
            raise OSError(
                "seek() in write mode cannot go backwards")
        old = self._pos
        if offset > self._pos:
            self.write(b"\x00" * (offset - self._pos))
        return old

    def tell(self) -> int:
        self._check_open()
        return self._pos

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            if self._mode != "rb":
                self._flush_buffer(zlib.Z_FINISH)
                trailer = (self._crc & 0xFFFFFFFF).to_bytes(
                    4, "little") + \
                    (self._isize & 0xFFFFFFFF).to_bytes(
                        4, "little")
                self._fileobj.write(trailer)
                if hasattr(self._fileobj, "flush"):
                    self._fileobj.flush()
        finally:
            if self._myfileobj is not None:
                self._myfileobj.close()

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any,
                 exc_tb: Any) -> bool:
        self.close()
        return False


class _TextGzipFile:
    def __init__(self, binary: Any, encoding: str,
                 errors: str, newline: Any):
        self._binary = binary
        self._encoding = encoding
        self._errors = errors
        self._newline = newline
        self.name = binary.name

    @property
    def closed(self) -> bool:
        return self._binary.closed

    def read(self, size: int = -1) -> str:
        if size is None or size < 0:
            text = self._binary.read().decode(
                self._encoding, self._errors)
            return self._translate(text)
        # approximate character count by decoding incrementally
        text = ""
        while len(text) < size:
            chunk = self._binary.read(size - len(text))
            if not chunk:
                break
            text += chunk.decode(self._encoding, self._errors)
        return self._translate(text)

    def _translate(self, text: str) -> str:
        if self._newline is None:
            return text.replace("\r\n", "\n").replace("\r", "\n")
        return text

    def readline(self, size: int = -1) -> str:
        return self._translate(
            self._binary.readline().decode(
                self._encoding, self._errors))

    def readlines(self, hint: int = -1) -> Any:
        return [self._translate(line.decode(
            self._encoding, self._errors))
            for line in self._binary.readlines()]

    def write(self, text: str) -> int:
        if self._newline is None or self._newline == "\n":
            data = text.replace("\n", os.linesep) \
                if self._newline is None else text
        else:
            data = text.replace("\n", self._newline)
        self._binary.write(data.encode(self._encoding,
                                       self._errors))
        return len(text)

    def writelines(self, lines: Any) -> None:
        for line in lines:
            self.write(line)

    def flush(self) -> None:
        self._binary.flush()

    def seek(self, offset: int, whence: int = 0) -> int:
        return self._binary.seek(offset, whence)

    def tell(self) -> int:
        return self._binary.tell()

    def close(self) -> None:
        self._binary.close()

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> str:
        line = self.readline()
        if not line:
            raise StopIteration
        return line

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any,
                 exc_tb: Any) -> bool:
        self.close()
        return False


def open(filename: Any, mode: str = "rb",
         compresslevel: int = 9, encoding: Any = None,
         errors: Any = None, newline: Any = None) -> Any:
    if "t" in mode:
        binary_mode = mode.replace("t", "b") \
            if "b" not in mode else mode
        binary = GzipFile(filename, binary_mode, compresslevel)
        return _TextGzipFile(
            binary, encoding if encoding else "utf-8",
            errors if errors else "strict", newline)
    if encoding is not None or errors is not None \
            or newline is not None:
        raise ValueError(
            "Argument 'encoding' not supported in binary mode"
            if encoding is not None else
            "Argument 'errors' not supported in binary mode"
            if errors is not None else
            "Argument 'newline' not supported in binary mode")
    return GzipFile(filename, mode, compresslevel)
'''

_ZIPFILE = r'''
# zipfile subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).
#
# ZipFile read/write/append, ZipInfo, ZIP_STORED/ZIP_DEFLATED
# via the zlib shim, ZIP64 read/write extras, data descriptors
# on read, UTF-8/cp437 filenames, archive/member comments,
# extract/extractall with path sanitisation, testzip, streaming
# open() for read and write.  Limits: the archive is buffered
# in memory (written to the file/fileobj on close; a fileobj is
# rewritten from offset 0); ZIP_BZIP2/ZIP_LZMA raise
# RuntimeError (no bz2/lzma shims); encrypted entries cannot be
# read or written (RuntimeError, like a missing password);
# multi-disk archives raise BadZipFile.
import os
import time
import warnings
import zlib
from typing import Any

__all__ = ["ZipFile", "ZipInfo", "BadZipFile", "BadZipfile",
           "LargeZipFile", "is_zipfile", "ZIP_STORED",
           "ZIP_DEFLATED", "ZIP_BZIP2", "ZIP_LZMA"]

ZIP_STORED = 0
ZIP_DEFLATED = 8
ZIP_BZIP2 = 12
ZIP_LZMA = 14

_LOCAL_SIG = 0x04034B50
_CENTRAL_SIG = 0x02014B50
_EOCD_SIG = 0x06054B50
_EOCD64_SIG = 0x06064B50
_EOCD64_LOC_SIG = 0x07064B50
_DD_SIG = 0x08074B50


class BadZipFile(Exception):
    pass


BadZipfile = BadZipFile


class LargeZipFile(Exception):
    pass


def _u16(data: bytes, pos: int) -> int:
    return data[pos] | (data[pos + 1] << 8)


def _u32(data: bytes, pos: int) -> int:
    return int.from_bytes(data[pos:pos + 4], "little")


def _u64(data: bytes, pos: int) -> int:
    return int.from_bytes(data[pos:pos + 8], "little")


def _p16(value: int) -> bytes:
    return (value & 0xFFFF).to_bytes(2, "little")


def _p32(value: int) -> bytes:
    return (value & 0xFFFFFFFF).to_bytes(4, "little")


def _p64(value: int) -> bytes:
    return (value & 0xFFFFFFFFFFFFFFFF).to_bytes(8, "little")


def _dos_time(date_time: Any) -> Any:
    year, month, day, hour, minute, second = date_time
    if year < 1980:
        year, month, day, hour, minute, second = \
            1980, 1, 1, 0, 0, 0
    dos_date = ((year - 1980) << 9) | (month << 5) | day
    dos_time = (hour << 11) | (minute << 5) | (second // 2)
    return (dos_time, dos_date)


def _dos_to_tuple(dos_time: int, dos_date: int) -> Any:
    return (((dos_date >> 9) & 0x7F) + 1980,
            max(1, (dos_date >> 5) & 0x0F),
            max(1, dos_date & 0x1F),
            (dos_time >> 11) & 0x1F,
            (dos_time >> 5) & 0x3F,
            (dos_time & 0x1F) * 2)


class ZipInfo:
    def __init__(self, filename: str = "NoName",
                 date_time: Any = (1980, 1, 1, 0, 0, 0)):
        self.filename = filename
        self.date_time = date_time
        self.compress_type = ZIP_STORED
        self.comment = b""
        self.extra = b""
        self.internal_attr = 0
        self.external_attr = 0
        self.create_system = 3 if os.name == "posix" else 0
        self.create_version = 20
        self.extract_version = 20
        self.flag_bits = 0
        self.volume = 0
        self.CRC = 0
        self.compress_size = 0
        self.file_size = 0
        self.header_offset = 0
        self._raw_time = 0

    def is_dir(self) -> bool:
        return self.filename.endswith("/")

    def __repr__(self) -> str:
        return "<ZipInfo filename=" + repr(self.filename) + \
            " file_size=" + str(self.file_size) + ">"


class _ZipExtFile:
    def __init__(self, data: bytes, name: str):
        self._data = data
        self._pos = 0
        self.name = name
        self._closed = False

    @property
    def closed(self) -> bool:
        return self._closed

    def readable(self) -> bool:
        return True

    def writable(self) -> bool:
        return False

    def seekable(self) -> bool:
        return True

    def read(self, size: int = -1) -> bytes:
        if self._closed:
            raise ValueError("I/O operation on closed file")
        if size is None or size < 0:
            size = len(self._data) - self._pos
        chunk = self._data[self._pos:self._pos + size]
        self._pos += len(chunk)
        return chunk

    def readline(self, size: int = -1) -> bytes:
        if self._closed:
            raise ValueError("I/O operation on closed file")
        if self._pos >= len(self._data):
            return b""
        end = self._data.find(b"\n", self._pos)
        end = len(self._data) if end < 0 else end + 1
        if size is not None and size >= 0 and end - self._pos > size:
            end = self._pos + size
        chunk = self._data[self._pos:end]
        self._pos = end
        return chunk

    def readlines(self, hint: int = -1) -> Any:
        lines = []
        total = 0
        while True:
            line = self.readline()
            if not line:
                break
            lines.append(line)
            total += len(line)
            if hint is not None and hint > 0 and total >= hint:
                break
        return lines

    def seek(self, offset: int, whence: int = 0) -> int:
        if whence == 0:
            pos = offset
        elif whence == 1:
            pos = self._pos + offset
        elif whence == 2:
            pos = len(self._data) + offset
        else:
            raise ValueError("invalid whence")
        if pos < 0:
            raise OSError("negative seek position")
        self._pos = pos
        return pos

    def tell(self) -> int:
        return self._pos

    def close(self) -> None:
        self._closed = True

    def __iter__(self) -> Any:
        return self

    def __next__(self) -> bytes:
        line = self.readline()
        if not line:
            raise StopIteration
        return line

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any,
                 exc_tb: Any) -> bool:
        self.close()
        return False


class _ZipWriteFile:
    def __init__(self, zip_file: Any, zinfo: Any,
                 compress_type: Any, compresslevel: Any):
        self._zip = zip_file
        self._zinfo = zinfo
        self._compress_type = compress_type
        self._compresslevel = compresslevel
        self._buffer = bytearray()
        self._closed = False
        self.name = zinfo.filename

    @property
    def closed(self) -> bool:
        return self._closed

    def writable(self) -> bool:
        return True

    def readable(self) -> bool:
        return False

    def write(self, data: Any) -> int:
        if self._closed:
            raise ValueError("I/O operation on closed file")
        if isinstance(data, str):
            raise TypeError(
                "a bytes-like object is required, not 'str'")
        raw = bytes(data)
        self._buffer += raw
        return len(raw)

    def writelines(self, lines: Any) -> None:
        for line in lines:
            self.write(line)

    def tell(self) -> int:
        return len(self._buffer)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._zip._write_entry(
            self._zinfo, bytes(self._buffer),
            self._compress_type, self._compresslevel)

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any,
                 exc_tb: Any) -> bool:
        self.close()
        return False


class ZipFile:
    def __init__(self, file: Any, mode: str = "r",
                 compression: int = ZIP_STORED,
                 allowZip64: bool = True,
                 compresslevel: Any = None,
                 strict_timestamps: bool = True):
        if mode not in ("r", "w", "a", "x"):
            raise ValueError("ZipFile requires mode 'r', 'w', "
                             "'x', or 'a'")
        if compression not in (ZIP_STORED, ZIP_DEFLATED,
                               ZIP_BZIP2, ZIP_LZMA):
            raise NotImplementedError(
                "That compression method is not supported")
        self.mode = mode
        self.compression = compression
        self.compresslevel = compresslevel
        self.allowZip64 = allowZip64
        self._strict_timestamps = strict_timestamps
        self._closed = False
        self._comment = b""
        self._entries = []
        self._data = b""
        self._path = None
        self._fileobj = None
        self._pwd = None
        self.NameToInfo = {}
        if isinstance(file, str):
            self._path = str(file)
            self.filename = str(file)
        else:
            self._fileobj = file
            self.filename = getattr(file, "name", None)
        if mode == "r":
            self._data = self._read_all()
            self._parse()
        elif mode == "a":
            try:
                self._data = self._read_all()
            except (OSError, IOError):
                self._data = b""
            if self._data:
                self._parse()
                # keep only the local-entry prefix
                self._data = self._data[:self._central_offset]
            else:
                self._data = b""
        elif mode == "x":
            if self._path is not None and os.path.exists(self._path):
                raise FileExistsError(
                    "[Errno 17] File exists: " + repr(self._path))
            self._data = b""
        else:
            self._data = b""
        self._rebuild_index()

    def _read_all(self) -> bytes:
        if self._path is not None:
            f = open(self._path, "rb")
            try:
                return f.read()
            finally:
                f.close()
        fileobj = self._fileobj
        try:
            fileobj.seek(0)
        except Exception:
            pass
        data = fileobj.read()
        return bytes(data) if data else b""

    def _rebuild_index(self) -> None:
        self.NameToInfo = {}
        for info in self._entries:
            self.NameToInfo[info.filename] = info

    @property
    def comment(self) -> bytes:
        return self._comment

    @comment.setter
    def comment(self, value: Any) -> None:
        if isinstance(value, str):
            value = value.encode("utf-8")
        self._comment = bytes(value)

    def _parse(self) -> None:
        data = self._data
        if len(data) < 22:
            raise BadZipFile("File is not a zip file")
        # find EOCD
        search = min(len(data), 22 + 65536)
        eocd = -1
        for pos in range(len(data) - 22, len(data) - search - 1,
                         -1):
            if _u32(data, pos) == _EOCD_SIG and \
                    pos + 22 + _u16(data, pos + 20) == len(data):
                eocd = pos
                break
        if eocd < 0:
            raise BadZipFile("File is not a zip file")
        disk = _u16(data, eocd + 4)
        cd_disk = _u16(data, eocd + 6)
        count = _u16(data, eocd + 10)
        cd_size = _u32(data, eocd + 12)
        cd_offset = _u32(data, eocd + 16)
        self._comment = data[eocd + 22:]
        if count == 0xFFFF or cd_size == 0xFFFFFFFF \
                or cd_offset == 0xFFFFFFFF:
            # ZIP64 locator sits just before the EOCD
            loc = eocd - 20
            if loc < 0 or _u32(data, loc) != _EOCD64_LOC_SIG:
                raise BadZipFile("File is not a zip file")
            eocd64 = _u64(data, loc + 8)
            if eocd64 + 56 > len(data) or \
                    _u32(data, eocd64) != _EOCD64_SIG:
                raise BadZipFile("File is not a zip file")
            disk = _u32(data, eocd64 + 16)
            cd_disk = _u32(data, eocd64 + 20)
            count = _u64(data, eocd64 + 32)
            cd_size = _u64(data, eocd64 + 40)
            cd_offset = _u64(data, eocd64 + 48)
        if disk != 0 or cd_disk != 0:
            raise BadZipFile(
                "zipfile does not support multi-disk archives")
        self._central_offset = cd_offset
        pos = cd_offset
        entries = []
        for _i in range(count):
            if pos + 46 > len(data) or \
                    _u32(data, pos) != _CENTRAL_SIG:
                raise BadZipFile("File is not a zip file")
            info = ZipInfo()
            info.create_version = _u16(data, pos + 4)
            info.create_system = info.create_version >> 8
            info.create_version = info.create_version & 0xFF
            info.extract_version = _u16(data, pos + 6)
            info.flag_bits = _u16(data, pos + 8)
            info.compress_type = _u16(data, pos + 10)
            dos_time = _u16(data, pos + 12)
            dos_date = _u16(data, pos + 14)
            info.date_time = _dos_to_tuple(dos_time, dos_date)
            info.CRC = _u32(data, pos + 16)
            info.compress_size = _u32(data, pos + 20)
            info.file_size = _u32(data, pos + 24)
            name_len = _u16(data, pos + 28)
            extra_len = _u16(data, pos + 30)
            comment_len = _u16(data, pos + 32)
            info.volume = _u16(data, pos + 34)
            info.internal_attr = _u16(data, pos + 36)
            info.external_attr = _u32(data, pos + 38)
            info.header_offset = _u32(data, pos + 42)
            name_bytes = data[pos + 46:pos + 46 + name_len]
            if info.flag_bits & 0x800:
                info.filename = name_bytes.decode("utf-8")
            else:
                info.filename = name_bytes.decode("cp437")
            info.extra = data[pos + 46 + name_len:
                              pos + 46 + name_len + extra_len]
            info.comment = data[pos + 46 + name_len + extra_len:
                                pos + 46 + name_len + extra_len
                                + comment_len]
            self._parse_zip64_extra(info)
            entries.append(info)
            pos += 46 + name_len + extra_len + comment_len
        self._entries = entries

    def _parse_zip64_extra(self, info: Any) -> None:
        extra = info.extra
        pos = 0
        while pos + 4 <= len(extra):
            tag = _u16(extra, pos)
            size = _u16(extra, pos + 2)
            body = extra[pos + 4:pos + 4 + size]
            if tag == 0x0001:
                p = 0
                if info.file_size == 0xFFFFFFFF and p + 8 <= len(body):
                    info.file_size = _u64(body, p)
                    p += 8
                if info.compress_size == 0xFFFFFFFF \
                        and p + 8 <= len(body):
                    info.compress_size = _u64(body, p)
                    p += 8
                if info.header_offset == 0xFFFFFFFF \
                        and p + 8 <= len(body):
                    info.header_offset = _u64(body, p)
                    p += 8
            pos += 4 + size

    def infolist(self) -> Any:
        return list(self._entries)

    def namelist(self) -> Any:
        return [info.filename for info in self._entries]

    def getinfo(self, name: str) -> Any:
        info = self.NameToInfo.get(name)
        if info is None:
            raise KeyError(
                "There is no item named " + repr(name)
                + " in the archive")
        return info

    def setpassword(self, pwd: Any) -> None:
        self._pwd = pwd

    def _entry_data(self, info: Any, pwd: Any) -> bytes:
        if info.flag_bits & 0x01:
            if pwd is None:
                pwd = self._pwd
            if pwd is None:
                raise RuntimeError(
                    "File " + repr(info.filename)
                    + " is encrypted, password required "
                    "for extraction")
            raise RuntimeError(
                "pyaot: encrypted zip entries are not supported")
        data = self._data
        pos = info.header_offset
        if pos + 30 > len(data) or _u32(data, pos) != _LOCAL_SIG:
            raise BadZipFile("File is not a zip file")
        name_len = _u16(data, pos + 26)
        extra_len = _u16(data, pos + 28)
        start = pos + 30 + name_len + extra_len
        comp = data[start:start + info.compress_size]
        if len(comp) < info.compress_size:
            raise BadZipFile("File is not a zip file")
        if info.compress_type == ZIP_STORED:
            out = comp
        elif info.compress_type == ZIP_DEFLATED:
            try:
                out = zlib.decompress(comp, -15)
            except zlib.error as exc:
                raise BadZipFile(
                    "Bad CRC-32 for file " + repr(info.filename)) \
                    from exc
        elif info.compress_type == ZIP_BZIP2:
            raise RuntimeError(
                "Compression type requires the (missing) "
                "bz2 module")
        elif info.compress_type == ZIP_LZMA:
            raise RuntimeError(
                "Compression type requires the (missing) "
                "lzma module")
        else:
            raise NotImplementedError(
                "That compression method is not supported")
        if len(out) != info.file_size:
            raise BadZipFile(
                "Bad CRC-32 for file " + repr(info.filename))
        if zlib.crc32(out) != info.CRC:
            raise BadZipFile(
                "Bad CRC-32 for file " + repr(info.filename))
        return out

    def read(self, name: Any, pwd: Any = None) -> bytes:
        info = name if isinstance(name, ZipInfo) \
            else self.getinfo(name)
        return self._entry_data(info, pwd)

    def open(self, name: Any, mode: str = "r", pwd: Any = None,
             force_zip64: bool = False) -> Any:
        if mode == "r":
            info = name if isinstance(name, ZipInfo) \
                else self.getinfo(name)
            return _ZipExtFile(self._entry_data(info, pwd),
                               info.filename)
        if mode == "w":
            if self.mode == "r":
                raise ValueError(
                    "open() requires mode 'w', 'x', or 'a'")
            if isinstance(name, ZipInfo):
                zinfo = name
            else:
                zinfo = ZipInfo(name, time.localtime()[:6])
                zinfo.compress_type = self.compression
                zinfo.external_attr = 0o600 << 16
            if zinfo.filename.endswith("/"):
                raise ValueError(
                    "Can't write to a directory: "
                    + repr(zinfo.filename))
            return _ZipWriteFile(self, zinfo, None, None)
        raise ValueError("open() requires mode 'r' or 'w'")

    def testzip(self) -> Any:
        for info in self._entries:
            try:
                self._entry_data(info, None)
            except BadZipFile:
                return info.filename
        return None

    def printdir(self, file: Any = None) -> None:
        lines = []
        for info in self._entries:
            lines.append(
                info.filename + " " + str(info.date_time)
                + " " + str(info.file_size))
        text = "\n".join(lines)
        if file is None:
            print(text)
        else:
            file.write(text + "\n")

    def _sanitize(self, name: str) -> str:
        # CPython extract() sanitisation
        name = name.replace("\\", "/")
        drive, name = os.path.splitdrive(name)
        invalid = ("", ".", "..")
        parts = [p for p in name.split(os.path.sep)
                 if p not in invalid]
        return os.path.sep.join(parts) if parts else ""

    def extract(self, member: Any, path: Any = None,
                pwd: Any = None) -> str:
        info = member if isinstance(member, ZipInfo) \
            else self.getinfo(member)
        target = self._sanitize(info.filename)
        if path is not None:
            target = os.path.join(str(path), target)
        if info.is_dir():
            os.makedirs(target, exist_ok=True)
            return target
        parent = os.path.dirname(target)
        if parent:
            os.makedirs(parent, exist_ok=True)
        data = self._entry_data(info, pwd)
        f = open(target, "wb")
        try:
            f.write(data)
        finally:
            f.close()
        mode = (info.external_attr >> 16) & 0xFFFF
        if mode:
            try:
                os.chmod(target, mode)
            except OSError:
                pass
        return target

    def extractall(self, path: Any = None, members: Any = None,
                   pwd: Any = None) -> None:
        if members is None:
            members = self._entries
        for member in members:
            self.extract(member, path, pwd)

    def _write_entry(self, zinfo: Any, data: bytes,
                     compress_type: Any,
                     compresslevel: Any) -> None:
        if self.mode == "r":
            raise ValueError(
                "writestr() requires mode 'w', 'x', or 'a'")
        if compress_type is None:
            compress_type = zinfo.compress_type
        if compresslevel is None:
            compresslevel = self.compresslevel
        if compress_type == ZIP_BZIP2:
            raise RuntimeError(
                "Compression type requires the (missing) "
                "bz2 module")
        if compress_type == ZIP_LZMA:
            raise RuntimeError(
                "Compression type requires the (missing) "
                "lzma module")
        if compress_type not in (ZIP_STORED, ZIP_DEFLATED):
            raise NotImplementedError(
                "That compression method is not supported")
        if zinfo.filename in self.NameToInfo:
            warnings.warn(
                "Duplicate name: " + repr(zinfo.filename),
                UserWarning)
        zinfo.compress_type = compress_type
        zinfo.file_size = len(data)
        zinfo.CRC = zlib.crc32(data)
        if compress_type == ZIP_DEFLATED:
            level = -1 if compresslevel is None else compresslevel
            obj = zlib.compressobj(level, zlib.DEFLATED, -15)
            comp = obj.compress(data)
            comp += obj.flush()
            if len(comp) >= len(data) and len(data) > 0:
                # CPython keeps DEFLATED even when larger; keep
                # the type but that is what it does too.
                pass
        else:
            comp = data
        zinfo.compress_size = len(comp)
        zinfo.header_offset = len(self._data)
        name_bytes, flag_bits = self._encode_name(zinfo.filename)
        zinfo.flag_bits = flag_bits
        dos_time, dos_date = _dos_time(zinfo.date_time)
        zip64 = self._needs_zip64(zinfo)
        if zip64 and not self.allowZip64:
            raise LargeZipFile("Filesize would require ZIP64")
        local_extra = self._zip64_extra(zinfo, local=True) \
            if zip64 else b""
        extract_version = 45 if zip64 else 20
        zinfo.extract_version = extract_version
        if zinfo.create_version < extract_version:
            zinfo.create_version = extract_version
        header = _p32(_LOCAL_SIG) + _p16(extract_version) + \
            _p16(flag_bits) + _p16(compress_type) + \
            _p16(dos_time) + _p16(dos_date) + \
            _p32(0xFFFFFFFF if zip64 else zinfo.CRC) + \
            _p32(0xFFFFFFFF if zip64 else zinfo.compress_size) + \
            _p32(0xFFFFFFFF if zip64 else zinfo.file_size) + \
            _p16(len(name_bytes)) + _p16(len(local_extra)) + \
            name_bytes + local_extra
        # CRC/sizes are known, so no data descriptor; but the
        # local header carries real values unless ZIP64.
        if zip64:
            header = _p32(_LOCAL_SIG) + _p16(extract_version) + \
                _p16(flag_bits) + _p16(compress_type) + \
                _p16(dos_time) + _p16(dos_date) + \
                _p32(zinfo.CRC) + _p32(0xFFFFFFFF) + \
                _p32(0xFFFFFFFF) + \
                _p16(len(name_bytes)) + _p16(len(local_extra)) + \
                name_bytes + local_extra
        self._data += header + comp
        self._entries.append(zinfo)
        self.NameToInfo[zinfo.filename] = zinfo

    def _needs_zip64(self, zinfo: Any) -> bool:
        return zinfo.file_size >= 0xFFFFFFFF or \
            zinfo.compress_size >= 0xFFFFFFFF or \
            zinfo.header_offset >= 0xFFFFFFFF

    def _zip64_extra(self, zinfo: Any, local: bool) -> bytes:
        body = b""
        if local or zinfo.file_size >= 0xFFFFFFFF:
            body += _p64(zinfo.file_size)
        if local or zinfo.compress_size >= 0xFFFFFFFF:
            body += _p64(zinfo.compress_size)
        if not local and zinfo.header_offset >= 0xFFFFFFFF:
            body += _p64(zinfo.header_offset)
        return _p16(0x0001) + _p16(len(body)) + body

    def _encode_name(self, name: str) -> Any:
        try:
            return (name.encode("ascii"), 0)
        except UnicodeEncodeError:
            return (name.encode("utf-8"), 0x800)

    def writestr(self, zinfo_or_arcname: Any, data: Any,
                 compress_type: Any = None,
                 compresslevel: Any = None) -> None:
        if isinstance(zinfo_or_arcname, ZipInfo):
            zinfo = zinfo_or_arcname
        else:
            zinfo = ZipInfo(zinfo_or_arcname,
                            time.localtime()[:6])
            zinfo.compress_type = self.compression
            zinfo.external_attr = 0o600 << 16
            if zinfo.filename.endswith("/"):
                zinfo.external_attr = (0o40775 << 16) | 0x10
        if isinstance(data, str):
            raw = data.encode("utf-8")
        else:
            raw = bytes(data)
        self._write_entry(zinfo, raw, compress_type,
                          compresslevel)

    def write(self, filename: str, arcname: Any = None,
              compress_type: Any = None,
              compresslevel: Any = None) -> None:
        if arcname is None:
            arcname = filename
            drive, arcname = os.path.splitdrive(arcname)
            while arcname[:1] in (os.path.sep, "/"):
                arcname = arcname[1:]
        st = os.stat(filename)
        is_dir = os.path.isdir(filename)
        if is_dir:
            if not arcname.endswith("/"):
                arcname += "/"
            data = b""
        else:
            f = open(str(filename), "rb")
            try:
                data = f.read()
            finally:
                f.close()
        zinfo = ZipInfo(arcname,
                        time.localtime(st.st_mtime)[:6])
        zinfo.compress_type = self.compression
        zinfo.external_attr = (st.st_mode & 0xFFFF) << 16
        if is_dir:
            zinfo.external_attr |= 0x10
        self._write_entry(zinfo, data, compress_type,
                          compresslevel)

    def _central_directory(self) -> bytes:
        out = bytearray()
        for info in self._entries:
            name_bytes, flag_bits = self._encode_name(
                info.filename)
            dos_time, dos_date = _dos_time(info.date_time)
            zip64 = self._needs_zip64(info)
            extra = info.extra
            # strip any existing zip64 extra, re-add if needed
            extra = self._strip_zip64(extra)
            if zip64:
                extra += self._zip64_extra(info, local=False)
            create_version = (info.create_system << 8) | \
                info.create_version
            out += _p32(_CENTRAL_SIG) + _p16(create_version) + \
                _p16(info.extract_version) + _p16(flag_bits) + \
                _p16(info.compress_type) + _p16(dos_time) + \
                _p16(dos_date) + _p32(info.CRC) + \
                _p32(0xFFFFFFFF if info.compress_size >= 0xFFFFFFFF
                     else info.compress_size) + \
                _p32(0xFFFFFFFF if info.file_size >= 0xFFFFFFFF
                     else info.file_size) + \
                _p16(len(name_bytes)) + _p16(len(extra)) + \
                _p16(len(info.comment)) + _p16(info.volume) + \
                _p16(info.internal_attr) + \
                _p32(info.external_attr) + \
                _p32(0xFFFFFFFF if info.header_offset >= 0xFFFFFFFF
                     else info.header_offset) + \
                name_bytes + extra + info.comment
        return bytes(out)

    def _strip_zip64(self, extra: bytes) -> bytes:
        out = bytearray()
        pos = 0
        while pos + 4 <= len(extra):
            tag = _u16(extra, pos)
            size = _u16(extra, pos + 2)
            if tag != 0x0001:
                out += extra[pos:pos + 4 + size]
            pos += 4 + size
        return bytes(out)

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self.mode == "r":
            return
        central = self._central_directory()
        cd_offset = len(self._data)
        count = len(self._entries)
        out = bytearray(self._data)
        out += central
        zip64 = count >= 0xFFFF or cd_offset >= 0xFFFFFFFF or \
            len(central) >= 0xFFFFFFFF
        if zip64:
            if not self.allowZip64:
                raise LargeZipFile(
                    "Archive size would require ZIP64")
            eocd64_offset = len(out)
            out += _p32(_EOCD64_SIG) + _p64(44) + \
                _p16(45) + _p16(45) + _p32(0) + _p32(0) + \
                _p64(count) + _p64(count) + \
                _p64(len(central)) + _p64(cd_offset)
            out += _p32(_EOCD64_LOC_SIG) + _p32(0) + \
                _p64(eocd64_offset) + _p32(1)
        out += _p32(_EOCD_SIG) + _p16(0) + _p16(0) + \
            _p16(min(count, 0xFFFF)) + _p16(min(count, 0xFFFF)) + \
            _p32(min(len(central), 0xFFFFFFFF)) + \
            _p32(min(cd_offset, 0xFFFFFFFF)) + \
            _p16(len(self._comment)) + self._comment
        data = bytes(out)
        if self._path is not None:
            f = open(self._path, "wb")
            try:
                f.write(data)
            finally:
                f.close()
        else:
            fileobj = self._fileobj
            try:
                fileobj.seek(0)
            except Exception:
                pass
            fileobj.write(data)
            try:
                fileobj.truncate(len(data))
            except Exception:
                pass
            if hasattr(fileobj, "flush"):
                fileobj.flush()
        self._data = data

    def __enter__(self) -> Any:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any,
                 exc_tb: Any) -> bool:
        self.close()
        return False


def is_zipfile(filename: Any) -> bool:
    try:
        if isinstance(filename, str):
            f = open(str(filename), "rb")
            try:
                data = f.read()
            finally:
                f.close()
        else:
            try:
                pos = filename.tell()
            except Exception:
                pos = None
            try:
                filename.seek(0)
            except Exception:
                pass
            data = filename.read()
            if pos is not None:
                try:
                    filename.seek(pos)
                except Exception:
                    pass
        if not data or len(data) < 22:
            return False
        import io
        ZipFile(io.BytesIO(bytes(data)))
        return True
    except Exception:
        return False
'''

_DIFFLIB = r'''
# difflib subset (embedded pyaot shim, standalone only; under
# --ffi the real stdlib module is used).  SequenceMatcher with
# CPython's Ratcliff-Obershelp algorithm (including autojunk
# popular-element handling), Differ, ndiff, unified_diff,
# context_diff, get_close_matches and restore.  Limits:
# HtmlDiff is not provided (raises NotImplementedError);
# sequences are materialised to lists on set_seqs.
from typing import Any

__all__ = ["get_close_matches", "SequenceMatcher", "Differ",
           "ndiff", "unified_diff", "context_diff", "restore",
           "IS_LINE_JUNK", "IS_CHARACTER_JUNK", "Match",
           "HtmlDiff"]


def IS_LINE_JUNK(line: str) -> bool:
    return line == "\n" or line.strip() == ""


def IS_CHARACTER_JUNK(ch: str) -> bool:
    return ch in " \t"


class Match:
    def __init__(self, a: int, b: int, size: int):
        self.a = a
        self.b = b
        self.size = size

    def __repr__(self) -> str:
        return ("Match(a=" + str(self.a) + ", b=" + str(self.b)
                + ", size=" + str(self.size) + ")")

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Match):
            return (self.a == other.a and self.b == other.b
                    and self.size == other.size)
        if isinstance(other, tuple):
            return (self.a, self.b, self.size) == other
        return False

    def __iter__(self):
        yield self.a
        yield self.b
        yield self.size

    def __getitem__(self, index: int) -> int:
        if index == 0 or index == -3:
            return self.a
        if index == 1 or index == -2:
            return self.b
        if index == 2 or index == -1:
            return self.size
        raise IndexError("tuple index out of range")

    def __len__(self) -> int:
        return 3


def _to_list(seq: Any) -> list:
    result: list = []
    for item in seq:
        result.append(item)
    return result


class SequenceMatcher:
    def __init__(self, isjunk: Any = None, a: Any = "",
                 b: Any = "", autojunk: bool = True):
        self.isjunk = isjunk
        self.autojunk = autojunk
        self.a: list = []
        self.b: list = []
        self.b2j: dict = {}
        self.isbjunk: dict = {}
        self.isbpopular: dict = {}
        self.matching_blocks: Any = None
        self.opcodes: Any = None
        self.fullbcount: Any = None
        self.set_seqs(a, b)

    def set_seqs(self, a: Any, b: Any):
        self.set_seq1(a)
        self.set_seq2(b)

    def set_seq1(self, a: Any):
        if a is self.a:
            return
        self.a = _to_list(a)
        self.matching_blocks = None
        self.opcodes = None

    def set_seq2(self, b: Any):
        if b is self.b:
            return
        self.b = _to_list(b)
        self.matching_blocks = None
        self.opcodes = None
        self.fullbcount = None
        self._chain_b()

    def _chain_b(self):
        b = self.b
        # Build locally and assign whole: mutating a dict read
        # back from a field does not write through in pyaot.
        b2j: dict = {}
        for i in range(len(b)):
            elt = b[i]
            indices = b2j.get(elt)
            if indices is None:
                b2j[elt] = [i]
            else:
                # Reassign: a list read out of an Any dict is a
                # copy, appending to it would not write through.
                b2j[elt] = indices + [i]
        isbjunk: dict = {}
        isjunk = self.isjunk
        if isjunk is not None:
            for elt in list(b2j.keys()):
                if isjunk(elt):
                    isbjunk[elt] = 1
                    del b2j[elt]
        isbpopular: dict = {}
        n = len(b)
        if self.autojunk and n >= 200:
            ntest = n // 100 + 1
            for elt in list(b2j.keys()):
                indices = b2j[elt]
                if len(indices) > ntest:
                    isbpopular[elt] = 1
                    del b2j[elt]
        self.b2j = b2j
        self.isbjunk = isbjunk
        self.isbpopular = isbpopular

    def find_longest_match(self, alo: int = 0, ahi: Any = None,
                           blo: int = 0, bhi: Any = None) -> Match:
        a = self.a
        b = self.b
        b2j = self.b2j
        isbjunk = self.isbjunk
        if ahi is None:
            ahi = len(a)
        if bhi is None:
            bhi = len(b)
        besti = alo
        bestj = blo
        bestsize = 0
        j2len: dict = {}
        for i in range(alo, ahi):
            newj2len: dict = {}
            indices = b2j.get(a[i])
            if indices is not None:
                for j in indices:
                    if j < blo:
                        continue
                    if j >= bhi:
                        break
                    k = j2len.get(j - 1, 0) + 1
                    newj2len[j] = k
                    if k > bestsize:
                        besti = i - k + 1
                        bestj = j - k + 1
                        bestsize = k
            j2len = newj2len
        while (besti > alo and bestj > blo
               and not isbjunk.get(b[bestj - 1], 0)
               and a[besti - 1] == b[bestj - 1]):
            besti -= 1
            bestj -= 1
            bestsize += 1
        while (besti + bestsize < ahi and bestj + bestsize < bhi
               and not isbjunk.get(b[bestj + bestsize], 0)
               and a[besti + bestsize] == b[bestj + bestsize]):
            bestsize += 1
        while (besti > alo and bestj > blo
               and isbjunk.get(b[bestj - 1], 0)
               and a[besti - 1] == b[bestj - 1]):
            besti -= 1
            bestj -= 1
            bestsize += 1
        while (besti + bestsize < ahi and bestj + bestsize < bhi
               and isbjunk.get(b[bestj + bestsize], 0)
               and a[besti + bestsize] == b[bestj + bestsize]):
            bestsize += 1
        return Match(besti, bestj, bestsize)

    def get_matching_blocks(self) -> list:
        if self.matching_blocks is not None:
            return self.matching_blocks
        la = len(self.a)
        lb = len(self.b)
        queue = [(0, la, 0, lb)]
        matching_blocks: list = []
        while queue:
            _q = queue.pop()
            alo = int(_q[0])
            ahi = int(_q[1])
            blo = int(_q[2])
            bhi = int(_q[3])
            match = self.find_longest_match(alo, ahi, blo, bhi)
            if match.size:
                matching_blocks.append(match)
                if alo < match.a and blo < match.b:
                    queue.append((alo, match.a, blo, match.b))
                if (match.a + match.size < ahi
                        and match.b + match.size < bhi):
                    queue.append((match.a + match.size, ahi,
                                  match.b + match.size, bhi))
        matching_blocks.sort(key=lambda m: (m.a, m.b, m.size))
        i1 = 0
        j1 = 0
        k1 = 0
        non_adjacent: list = []
        for match in matching_blocks:
            if i1 + k1 == match.a and j1 + k1 == match.b:
                k1 += match.size
            else:
                if k1:
                    non_adjacent.append(Match(i1, j1, k1))
                i1 = match.a
                j1 = match.b
                k1 = match.size
        if k1:
            non_adjacent.append(Match(i1, j1, k1))
        non_adjacent.append(Match(la, lb, 0))
        self.matching_blocks = non_adjacent
        return non_adjacent

    def get_opcodes(self) -> list:
        if self.opcodes is not None:
            return self.opcodes
        i = 0
        j = 0
        opcodes: list = []
        for match in self.get_matching_blocks():
            tag = ""
            if i < match.a and j < match.b:
                tag = "replace"
            elif i < match.a:
                tag = "delete"
            elif j < match.b:
                tag = "insert"
            if tag:
                opcodes.append((tag, i, match.a, j, match.b))
            i = match.a + match.size
            j = match.b + match.size
            if match.size:
                opcodes.append(("equal", match.a, i, match.b, j))
        self.opcodes = opcodes
        return opcodes

    def get_grouped_opcodes(self, n: int = 3) -> list:
        codes = self.get_opcodes()
        if not codes:
            codes = [("equal", 0, 1, 0, 1)]
        if codes[0][0] == "equal":
            _c = codes[0]
            tag = _c[0]
            i1 = int(_c[1])
            i2 = int(_c[2])
            j1 = int(_c[3])
            j2 = int(_c[4])
            codes[0] = (tag, max(i1, i2 - n), i2,
                        max(j1, j2 - n), j2)
        if codes[-1][0] == "equal":
            _c = codes[-1]
            tag = _c[0]
            i1 = int(_c[1])
            i2 = int(_c[2])
            j1 = int(_c[3])
            j2 = int(_c[4])
            codes[-1] = (tag, i1, min(i2, i1 + n),
                         j1, min(j2, j1 + n))
        nn = n + n
        group: list = []
        groups: list = []
        for _c in codes:
            tag = _c[0]
            i1 = int(_c[1])
            i2 = int(_c[2])
            j1 = int(_c[3])
            j2 = int(_c[4])
            if tag == "equal" and i2 - i1 > nn:
                group.append((tag, i1, min(i2, i1 + n),
                              j1, min(j2, j1 + n)))
                groups.append(group)
                group = [(tag, max(i1, i2 - n), i2,
                          max(j1, j2 - n), j2)]
                continue
            group.append((tag, i1, i2, j1, j2))
        if group and not (len(group) == 1 and group[0][0] == "equal"):
            groups.append(group)
        return groups

    def ratio(self) -> float:
        matches = 0
        for match in self.get_matching_blocks():
            matches += match.size
        return _calculate_ratio(matches, len(self.a) + len(self.b))

    def quick_ratio(self) -> float:
        if self.fullbcount is None:
            fullbcount: dict = {}
            for elt in self.b:
                fullbcount[elt] = fullbcount.get(elt, 0) + 1
            self.fullbcount = fullbcount
        avail: dict = {}
        matches = 0
        for elt in self.a:
            numb = self.fullbcount.get(elt, 0)
            if numb == 0:
                continue
            have = avail.get(elt, 0)
            if have < numb:
                matches += 1
                avail[elt] = have + 1
        return _calculate_ratio(matches, len(self.a) + len(self.b))

    def real_quick_ratio(self) -> float:
        la = len(self.a)
        lb = len(self.b)
        return _calculate_ratio(min(la, lb), la + lb)


def _calculate_ratio(matches: int, length: int) -> float:
    if length:
        return 2.0 * matches / length
    return 1.0


def get_close_matches(word: Any, possibilities: Any, n: int = 3,
                      cutoff: float = 0.6) -> list:
    if n <= 0:
        raise ValueError("n must be > 0: " + str(n))
    if not 0.0 <= cutoff <= 1.0:
        raise ValueError("cutoff must be in [0.0, 1.0]: "
                         + str(cutoff))
    result: list = []
    matcher = SequenceMatcher()
    matcher.set_seq2(word)
    for possibility in possibilities:
        matcher.set_seq1(possibility)
        if (matcher.real_quick_ratio() >= cutoff
                and matcher.quick_ratio() >= cutoff
                and matcher.ratio() >= cutoff):
            result.append((matcher.ratio(), possibility))
    result.sort(key=lambda item: item[0], reverse=True)
    close: list = []
    for ratio, possibility in result[:n]:
        close.append(possibility)
    return close


class Differ:
    def __init__(self, linejunk: Any = None, charjunk: Any = None):
        self.linejunk = linejunk
        self.charjunk = charjunk

    def compare(self, a: Any, b: Any) -> list:
        cruncher = SequenceMatcher(self.linejunk, a, b)
        result: list = []
        for _op in cruncher.get_opcodes():
            tag = _op[0]
            alo = int(_op[1])
            ahi = int(_op[2])
            blo = int(_op[3])
            bhi = int(_op[4])
            if tag == "replace":
                for line in self._fancy_replace(a, alo, ahi,
                                                b, blo, bhi):
                    result.append(line)
            elif tag == "delete":
                for line in self._dump("-", a, alo, ahi):
                    result.append(line)
            elif tag == "insert":
                for line in self._dump("+", b, blo, bhi):
                    result.append(line)
            elif tag == "equal":
                for line in self._dump(" ", a, alo, ahi):
                    result.append(line)
        return result

    def _dump(self, tag: str, x: Any, lo: int, hi: int) -> list:
        result: list = []
        for i in range(lo, hi):
            result.append(tag + " " + x[i])
        return result

    def _plain_replace(self, a: Any, alo: int, ahi: int,
                       b: Any, blo: int, bhi: int) -> list:
        result: list = []
        # Dump the shorter block first (CPython order).
        if bhi - blo < ahi - alo:
            for line in self._dump("+", b, blo, bhi):
                result.append(line)
            for line in self._dump("-", a, alo, ahi):
                result.append(line)
        else:
            for line in self._dump("-", a, alo, ahi):
                result.append(line)
            for line in self._dump("+", b, blo, bhi):
                result.append(line)
        return result

    def _fancy_replace(self, a: Any, alo: int, ahi: int,
                       b: Any, blo: int, bhi: int) -> list:
        best_ratio = 0.74
        cutoff = 0.75
        cruncher = SequenceMatcher(self.charjunk)
        # -1 sentinels: None-initialised int locals do not
        # keep None in pyaot inference.
        eqi = -1
        eqj = -1
        besti = -1
        bestj = -1
        for j in range(blo, bhi):
            bj = b[j]
            cruncher.set_seq2(bj)
            for i in range(alo, ahi):
                ai = a[i]
                if ai == bj:
                    if eqi < 0:
                        eqi = i
                        eqj = j
                    continue
                cruncher.set_seq1(ai)
                if (cruncher.real_quick_ratio() > best_ratio
                        and cruncher.quick_ratio() > best_ratio
                        and cruncher.ratio() > best_ratio):
                    best_ratio = cruncher.ratio()
                    besti = i
                    bestj = j
        if best_ratio < cutoff:
            if eqi < 0:
                return self._plain_replace(a, alo, ahi, b, blo, bhi)
            result: list = []
            for line in self._fancy_helper(a, alo, eqi, b, blo, eqj):
                result.append(line)
            result.append("  " + a[eqi])
            for line in self._fancy_helper(a, eqi + 1, ahi,
                                           b, eqj + 1, bhi):
                result.append(line)
            return result
        result = []
        for line in self._fancy_helper(a, alo, besti, b, blo, bestj):
            result.append(line)
        aelt = a[besti]
        belt = b[bestj]
        atags = ""
        btags = ""
        cruncher.set_seqs(aelt, belt)
        for _op in cruncher.get_opcodes():
            tag = _op[0]
            ai1 = int(_op[1])
            ai2 = int(_op[2])
            bj1 = int(_op[3])
            bj2 = int(_op[4])
            la = ai2 - ai1
            lb = bj2 - bj1
            if tag == "replace":
                atags += "^" * la
                btags += "^" * lb
            elif tag == "delete":
                atags += "-" * la
            elif tag == "insert":
                btags += "+" * lb
            elif tag == "equal":
                atags += " " * la
                btags += " " * lb
        result.append("- " + aelt)
        if atags.strip():
            result.append("? " + atags + "\n")
        result.append("+ " + belt)
        if btags.strip():
            result.append("? " + btags + "\n")
        for line in self._fancy_helper(a, besti + 1, ahi,
                                       b, bestj + 1, bhi):
            result.append(line)
        return result

    def _fancy_helper(self, a: Any, alo: int, ahi: int,
                      b: Any, blo: int, bhi: int) -> list:
        result: list = []
        if alo < ahi:
            if blo < bhi:
                for line in self._fancy_replace(a, alo, ahi,
                                                b, blo, bhi):
                    result.append(line)
            else:
                for line in self._dump("-", a, alo, ahi):
                    result.append(line)
        elif blo < bhi:
            for line in self._dump("+", b, blo, bhi):
                result.append(line)
        return result


def ndiff(a: Any, b: Any, linejunk: Any = None,
          charjunk: Any = IS_CHARACTER_JUNK) -> list:
    return Differ(linejunk, charjunk).compare(a, b)


def restore(delta: Any, which: int) -> list:
    if which not in (1, 2):
        raise ValueError("unknown delta choice (must be 1 or 2): "
                         + str(which))
    result: list = []
    for line in delta:
        if line[:2] == "? ":
            continue
        if which == 1 and line[:2] in ("- ", "  "):
            result.append(line[2:])
        elif which == 2 and line[:2] in ("+ ", "  "):
            result.append(line[2:])
    return result


def _format_range_unified(start: int, stop: int) -> str:
    beginning = start + 1
    length = stop - start
    if length == 1:
        return str(beginning)
    if not length:
        beginning -= 1
    return str(beginning) + "," + str(length)


def unified_diff(a: Any, b: Any, fromfile: str = "",
                 tofile: str = "", fromfiledate: str = "",
                 tofiledate: str = "", n: int = 3,
                 lineterm: str = "\n") -> list:
    result: list = []
    started = False
    matcher = SequenceMatcher(None, a, b)
    for group in matcher.get_grouped_opcodes(n):
        if not started:
            started = True
            fromdate = "\t" + fromfiledate if fromfiledate else ""
            todate = "\t" + tofiledate if tofiledate else ""
            result.append("--- " + fromfile + fromdate + lineterm)
            result.append("+++ " + tofile + todate + lineterm)
        first = group[0]
        last = group[-1]
        file1_range = _format_range_unified(int(first[1]),
                                            int(last[2]))
        file2_range = _format_range_unified(int(first[3]),
                                            int(last[4]))
        result.append("@@ -" + file1_range + " +" + file2_range
                      + " @@" + lineterm)
        for _op in group:
            tag = _op[0]
            i1 = int(_op[1])
            i2 = int(_op[2])
            j1 = int(_op[3])
            j2 = int(_op[4])
            if tag == "equal":
                for line in a[i1:i2]:
                    result.append(" " + line)
                continue
            if tag in ("replace", "delete"):
                for line in a[i1:i2]:
                    result.append("-" + line)
            if tag in ("replace", "insert"):
                for line in b[j1:j2]:
                    result.append("+" + line)
    return result


def _format_range_context(start: int, stop: int) -> str:
    beginning = start + 1
    length = stop - start
    if not length:
        beginning -= 1
    if length <= 1:
        return str(beginning)
    return str(beginning) + "," + str(beginning + length - 1)


def context_diff(a: Any, b: Any, fromfile: str = "",
                 tofile: str = "", fromfiledate: str = "",
                 tofiledate: str = "", n: int = 3,
                 lineterm: str = "\n") -> list:
    result: list = []
    started = False
    matcher = SequenceMatcher(None, a, b)
    for group in matcher.get_grouped_opcodes(n):
        if not started:
            started = True
            fromdate = "\t" + fromfiledate if fromfiledate else ""
            todate = "\t" + tofiledate if tofiledate else ""
            result.append("*** " + fromfile + fromdate + lineterm)
            result.append("--- " + tofile + todate + lineterm)
        first = group[0]
        last = group[-1]
        result.append("***************" + lineterm)
        result.append("*** " + _format_range_context(int(first[1]),
                                                     int(last[2]))
                      + " ****" + lineterm)
        has_change = False
        for _op in group:
            tag = _op[0]
            i1 = int(_op[1])
            i2 = int(_op[2])
            j1 = int(_op[3])
            j2 = int(_op[4])
            if tag == "insert":
                continue
            has_change = True
            if tag == "equal":
                for line in a[i1:i2]:
                    result.append("  " + line)
                continue
            marker = "! " if tag == "replace" else "- "
            for line in a[i1:i2]:
                result.append(marker + line)
        if not has_change:
            pass
        result.append("--- " + _format_range_context(int(first[3]),
                                                     int(last[4]))
                      + " ----" + lineterm)
        for _op in group:
            tag = _op[0]
            i1 = int(_op[1])
            i2 = int(_op[2])
            j1 = int(_op[3])
            j2 = int(_op[4])
            if tag == "delete":
                continue
            if tag == "equal":
                for line in b[j1:j2]:
                    result.append("  " + line)
                continue
            marker = "! " if tag == "replace" else "+ "
            for line in b[j1:j2]:
                result.append(marker + line)
    return result


class HtmlDiff:
    def __init__(self, tabsize: int = 8, wrapcolumn: Any = None,
                 linejunk: Any = None, charjunk: Any = None):
        raise NotImplementedError(
            "difflib.HtmlDiff is not supported in pyaot standalone; "
            "use --ffi for the real stdlib module")
'''

_HTTPCORE = r'''
# Shared HTTP client core for the aiohttp/requests shims
# (embedded pyaot shim, standalone only).
#
# Real HTTP/1.1 over the http.client + socket shims: redirects,
# gzip, cookies, query params, basic auth from URL, http://
# proxies (absolute-URI form).  Limits: no TLS -- https:// and
# wss:// raise TlsError (documented; use --ffi for real ssl);
# response bodies are fully buffered (streaming APIs iterate
# over the buffer); no connection pooling/keep-alive reuse.
import base64
import gzip
import http.client
import urllib.parse
from typing import Any


class TlsError(Exception):
    pass


class ConnError(Exception):
    pass


class TimeoutErr(Exception):
    pass


class RedirectError(Exception):
    def __init__(self, message: str, history: Any = None):
        super().__init__(message)
        self.history = history if history is not None else []


class CIMultiDict:
    """Case-insensitive multi-value header mapping."""

    def __init__(self, pairs: Any = None):
        self._pairs: list[Any] = []
        if pairs:
            for pair in pairs:
                self._pairs.append((str(pair[0]), str(pair[1])))

    def add(self, name: str, value: Any) -> None:
        self._pairs.append((str(name), str(value)))

    def __setitem__(self, name: str, value: Any) -> None:
        lower = str(name).lower()
        kept: list[Any] = []
        for pair in self._pairs:
            if str(pair[0]).lower() != lower:
                kept.append(pair)
        kept.append((str(name), str(value)))
        self._pairs = kept

    def __getitem__(self, name: str) -> str:
        value = self.get(name)
        if value is None:
            raise KeyError(name)
        return str(value)

    def get(self, name: str, default: Any = None) -> Any:
        lower = str(name).lower()
        for pair in self._pairs:
            if str(pair[0]).lower() == lower:
                return pair[1]
        return default

    def getall(self, name: str, default: Any = None) -> Any:
        lower = str(name).lower()
        values: list[Any] = []
        for pair in self._pairs:
            if str(pair[0]).lower() == lower:
                values.append(pair[1])
        if values:
            return values
        if default is None:
            raise KeyError(name)
        return default

    def get_list(self, name: str, default: Any = None) -> Any:
        return self.getall(name, default)

    def __contains__(self, name: str) -> bool:
        return self.get(name) is not None

    def keys(self) -> Any:
        seen: list[Any] = []
        for pair in self._pairs:
            if str(pair[0]).lower() not in [str(k).lower()
                                            for k in seen]:
                seen.append(pair[0])
        return seen

    def values(self) -> Any:
        return [self[key] for key in self.keys()]

    def items(self) -> Any:
        return [(key, self[key]) for key in self.keys()]

    def __iter__(self) -> Any:
        for key in self.keys():
            yield key

    def __len__(self) -> int:
        return len(self.keys())

    def copy(self) -> Any:
        return CIMultiDict(self._pairs)

    def update(self, other: Any) -> None:
        if other is None:
            return
        if hasattr(other, "items"):
            for key, value in other.items():
                self[key] = value
        else:
            for pair in other:
                self[pair[0]] = pair[1]

    def __repr__(self) -> str:
        return "CIMultiDict(" + repr(self._pairs) + ")"


def header_pairs(headers: Any) -> Any:
    pairs: list[Any] = []
    if headers is None:
        return pairs
    if hasattr(headers, "_pairs"):
        return list(headers._pairs)
    if hasattr(headers, "items"):
        for key, value in headers.items():
            pairs.append((str(key), str(value)))
        return pairs
    for pair in headers:
        pairs.append((str(pair[0]), str(pair[1])))
    return pairs


def merge_headers(base: Any, extra: Any) -> Any:
    result = CIMultiDict(header_pairs(base))
    for pair in header_pairs(extra):
        result[pair[0]] = pair[1]
    return result


def encode_params(params: Any) -> str:
    if params is None:
        return ""
    parts: list[Any] = []
    if isinstance(params, str):
        return params
    if hasattr(params, "items"):
        items: Any = list(params.items())
    else:
        items = list(params)
    for pair in items:
        key = str(pair[0])
        value = pair[1]
        if isinstance(value, (list, tuple)):
            for item in value:
                parts.append(urllib.parse.quote_plus(key) + "=" +
                             urllib.parse.quote_plus(str(item)))
        elif value is not None:
            parts.append(urllib.parse.quote_plus(key) + "=" +
                         urllib.parse.quote_plus(str(value)))
    return "&".join(parts)


def join_url(base: str, url: str) -> str:
    if "://" in url or not base:
        return url
    if url.startswith("//"):
        scheme = base.split("://")[0] if "://" in base else "http"
        return scheme + ":" + url
    if url.startswith("/"):
        parsed = urllib.parse.urlparse(base)
        return (parsed.scheme + "://" + parsed.netloc + url)
    if base.endswith("/"):
        return base + url
    return base + "/" + url


def _resolve_redirect(current: str, location: str) -> str:
    if "://" in location:
        return location
    parsed = urllib.parse.urlparse(current)
    if location.startswith("//"):
        return parsed.scheme + ":" + location
    if location.startswith("/"):
        return parsed.scheme + "://" + parsed.netloc + location
    path = parsed.path
    if "/" in path:
        path = path.rpartition("/")[0] + "/"
    else:
        path = "/"
    return (parsed.scheme + "://" + parsed.netloc + path +
            location)


class Raw:
    def __init__(self, status: int, reason: str, headers: Any,
                 body: bytes, url: str):
        self.status = status
        self.reason = reason
        self.headers = headers
        self.body = body
        self.url = url
        self.history: list[Any] = []
        self.cookies: list[Any] = []


def _parse_set_cookies(headers: Any, jar: list) -> None:
    for value in headers.getall("Set-Cookie", []):
        first = str(value).split(";")[0]
        if "=" in first:
            parts = first.partition("=")
            jar = _jar_set(jar, str(parts[0]).strip(),
                           str(parts[2]).strip())
    return jar


def _jar_set(jar: list, name: str, value: str) -> list:
    for i in range(len(jar)):
        if jar[i][0] == name:
            jar[i] = (name, value)
            return jar
    jar.append((name, value))
    return jar


def fetch(method: str, url: str, headers: Any = None,
          body: Any = None, timeout: Any = None,
          allow_redirects: bool = True, max_redirects: int = 30,
          proxy: Any = None, cookies: Any = None) -> Any:
    jar: list[Any] = []
    if cookies:
        if hasattr(cookies, "items"):
            for key in cookies:
                jar = _jar_set(jar, str(key), str(cookies[key]))
    history: list[Any] = []
    current_url = url
    current_method = method.upper()
    current_body = body
    for _hop in range(max_redirects + 2):
        parsed = urllib.parse.urlparse(current_url)
        scheme = parsed.scheme.lower() if parsed.scheme else "http"
        if scheme in ("https", "wss"):
            raise TlsError(
                "pyaot: HTTPS/TLS is not supported in the "
                "standalone runtime (no ssl shim); use --ffi "
                "for real TLS: " + current_url)
        if scheme not in ("http", "ws"):
            raise ConnError("unsupported URL scheme: " + scheme)
        host = parsed.hostname
        if not host:
            raise ConnError("invalid URL (no host): " + current_url)
        port = parsed.port
        if port is None or int(port) < 0:
            port = 80
        path = parsed.path if parsed.path else "/"
        if parsed.query:
            path = path + "?" + parsed.query
        hdrs = CIMultiDict(header_pairs(headers))
        if hdrs.get("Accept-Encoding") is None:
            hdrs["Accept-Encoding"] = "gzip"
        if parsed.username:
            user = urllib.parse.unquote(str(parsed.username))
            password = ""
            if parsed.password:
                password = urllib.parse.unquote(str(parsed.password))
            token = base64.b64encode(
                (user + ":" + password).encode()).decode()
            if hdrs.get("Authorization") is None:
                hdrs["Authorization"] = "Basic " + token
        if jar and hdrs.get("Cookie") is None:
            hdrs["Cookie"] = "; ".join(
                [str(pair[0]) + "=" + str(pair[1])
                 for pair in jar])
        connect_host = str(host)
        connect_port = int(port)
        request_target = path
        if proxy:
            proxy_text = str(proxy)
            if proxy_text.startswith("https://"):
                raise TlsError(
                    "pyaot: https proxies need TLS (not "
                    "supported standalone): " + proxy_text)
            pparsed = urllib.parse.urlparse(
                proxy_text if "://" in proxy_text
                else "http://" + proxy_text)
            if pparsed.hostname:
                connect_host = str(pparsed.hostname)
                connect_port = int(pparsed.port) \
                    if pparsed.port is not None and \
                    int(pparsed.port) >= 0 else 80
                request_target = current_url
                if pparsed.username:
                    puser = urllib.parse.unquote(
                        str(pparsed.username))
                    ppass = ""
                    if pparsed.password:
                        ppass = urllib.parse.unquote(
                            str(pparsed.password))
                    ptoken = base64.b64encode(
                        (puser + ":" + ppass).encode()).decode()
                    hdrs["Proxy-Authorization"] = "Basic " + ptoken
        conn = http.client.HTTPConnection(
            connect_host, connect_port, timeout=timeout)
        try:
            conn.request(current_method, request_target,
                         body=current_body,
                         headers=dict(hdrs.items()))
            resp = conn.getresponse()
            data = resp.read()
            resp_headers = CIMultiDict(resp.getheaders())
            status = int(resp.status)
            reason = str(resp.reason)
        except TimeoutError as exc:
            raise TimeoutErr(str(exc))
        except OSError as exc:
            message = str(exc)
            if "Errno 11" in message or "Errno 110" in message or \
                    "timed out" in message.lower():
                raise TimeoutErr(message)
            raise ConnError(message)
        finally:
            conn.close()
        encoding = resp_headers.get("Content-Encoding")
        if encoding and "gzip" in str(encoding).lower() and data:
            try:
                data = gzip.decompress(data)
            except Exception:
                pass
        raw = Raw(status, reason, resp_headers, data, current_url)
        jar = _parse_set_cookies(resp_headers, jar)
        location = resp_headers.get("Location")
        if allow_redirects and location and status in (
                301, 302, 303, 307, 308):
            if len(history) >= max_redirects:
                raise RedirectError(
                    "too many redirects", history + [raw])
            history.append(raw)
            current_url = _resolve_redirect(current_url,
                                            str(location))
            if status == 303 or (status in (301, 302) and
                                 current_method == "POST"):
                current_method = "GET"
                current_body = None
            continue
        raw.history = history
        raw.cookies = jar
        return raw
    raise RedirectError("too many redirects", history)
'''

_AIOHTTP = r'''
# aiohttp client subset (embedded pyaot shim, standalone only;
# under --ffi the real aiohttp package is used).
#
# Covers what g4f uses: ClientSession get/post/put/delete/head/
# patch/request as async context managers (and awaitable),
# ClientResponse status/reason/headers/cookies/url, async
# text()/read()/json(), content stream (read/readline/iter_any/
# async iteration over lines), raise_for_status, ClientTimeout,
# TCPConnector/BaseConnector/UnixConnector, FormData, CookieJar,
# ClientError hierarchy, WSMsgType.
# Limits: real HTTP only -- https:// raises ClientConnectorError
# (no TLS in the standalone runtime; use --ffi); bodies are
# fully buffered before the response is returned (streaming
# iterates the buffer, not the socket); requests run
# synchronously inside the coroutine (no concurrent I/O);
# ws_connect raises ClientError (no WebSocket client);
# aiohttp.web is a stub (server side not implemented).
import json
import urllib.parse
from typing import Any

import _pyaot_httpcore as _core

__version__ = "3.0-pyaot"


class ClientError(Exception):
    pass


class ClientConnectionError(ClientError):
    pass


class ClientConnectorError(ClientConnectionError):
    def __init__(self, message: str = "", os_error: Any = None):
        super().__init__(message)
        self.os_error = os_error


class ServerConnectionError(ClientConnectionError):
    pass


class ServerDisconnectedError(ServerConnectionError):
    pass


class ServerTimeoutError(ServerConnectionError, TimeoutError):
    pass


class ClientPayloadError(ClientError):
    pass


class InvalidURL(ClientError, ValueError):
    pass


class TooManyRedirects(ClientError):
    def __init__(self, message: str = "", history: Any = None):
        super().__init__(message)
        self.history = history if history is not None else []


class ClientResponseError(ClientError):
    def __init__(self, request_info: Any = None,
                 history: Any = None, status: int = 0,
                 message: str = "", headers: Any = None):
        super().__init__(str(status) + ", message=" +
                         repr(message))
        self.request_info = request_info
        self.history = history if history is not None else []
        self.status = status
        self.message = message
        self.headers = headers


class ContentTypeError(ClientResponseError):
    pass


class WSServerHandshakeError(ClientResponseError):
    pass


class WSMsgType:
    TEXT = 1
    BINARY = 2
    PING = 9
    PONG = 10
    CLOSE = 8
    CLOSING = 257
    CLOSED = 258
    ERROR = 259


class ClientTimeout:
    def __init__(self, total: Any = None, connect: Any = None,
                 sock_read: Any = None, sock_connect: Any = None,
                 ceil_threshold: Any = None):
        self.total = total
        self.connect = connect
        self.sock_read = sock_read
        self.sock_connect = sock_connect

    def __repr__(self) -> str:
        return ("ClientTimeout(total=" + repr(self.total) +
                ", connect=" + repr(self.connect) +
                ", sock_read=" + repr(self.sock_read) + ")")


def _timeout_value(timeout: Any) -> Any:
    if timeout is None:
        return None
    if isinstance(timeout, ClientTimeout):
        if timeout.total is not None:
            return float(timeout.total)
        if timeout.sock_read is not None:
            return float(timeout.sock_read)
        if timeout.connect is not None:
            return float(timeout.connect)
        return None
    return float(timeout)


class BaseConnector:
    def __init__(self, *args: Any, **kwargs: Any):
        self._closed = False

    @property
    def closed(self) -> bool:
        return self._closed

    async def close(self) -> None:
        self._closed = True


class TCPConnector(BaseConnector):
    def __init__(self, limit: int = 100,
                 limit_per_host: int = 0,
                 keepalive_timeout: Any = None,
                 ttl_dns_cache: Any = None,
                 enable_cleanup_closed: bool = False,
                 ssl: Any = None, ssl_context: Any = None,
                 family: Any = None, **kwargs: Any):
        super().__init__()
        self._limit = limit
        self._limit_per_host = limit_per_host


class UnixConnector(BaseConnector):
    def __init__(self, path: str = "", **kwargs: Any):
        super().__init__()
        self._path = path


class CookieJar:
    def __init__(self, unsafe: bool = False, **kwargs: Any):
        self._unsafe = unsafe
        self._cookies: dict[str, str] = {}

    def update_cookies(self, cookies: Any) -> None:
        if cookies and hasattr(cookies, "items"):
            for key, value in cookies.items():
                self._cookies[str(key)] = str(value)

    def clear(self) -> None:
        self._cookies = {}


class FormData:
    def __init__(self, fields: Any = None,
                 default_to_multipart: bool = True):
        self._fields: list[Any] = []
        self._default_to_multipart = default_to_multipart
        if fields:
            if hasattr(fields, "items"):
                for key, value in fields.items():
                    self.add_field(str(key), value)
            else:
                for pair in fields:
                    self.add_field(str(pair[0]), pair[1])

    def add_field(self, name: str, value: Any,
                  content_type: Any = None,
                  filename: Any = None,
                  content_transfer_encoding: Any = None) -> None:
        self._fields.append((name, value, content_type, filename))

    def add_fields(self, fields: Any) -> None:
        if hasattr(fields, "items"):
            for key, value in fields.items():
                self.add_field(str(key), value)
        else:
            for pair in fields:
                self.add_field(str(pair[0]), pair[1])

    def _is_multipart(self) -> bool:
        if self._default_to_multipart:
            return True
        for field in self._fields:
            if field[3] is not None or \
                    isinstance(field[1], (bytes, bytearray)):
                return True
        return False

    def _encode(self) -> Any:
        if not self._is_multipart():
            pairs: list[Any] = []
            for field in self._fields:
                pairs.append((field[0], str(field[1])))
            body = _core.encode_params(pairs)
            return (body.encode(),
                    "application/x-www-form-urlencoded")
        boundary = "----pyaotFormBoundary7MA4YWxkTrZu0gW"
        chunks: list[Any] = []
        for field in self._fields:
            name = field[0]
            value = field[1]
            content_type = field[2]
            filename = field[3]
            head = ("--" + boundary + "\r\n"
                    "Content-Disposition: form-data; name=\"" +
                    name + "\"")
            if filename is not None:
                head += "; filename=\"" + str(filename) + "\""
            head += "\r\n"
            if content_type:
                head += "Content-Type: " + str(content_type) + "\r\n"
            head += "\r\n"
            chunks.append(head.encode())
            if isinstance(value, (bytes, bytearray)):
                chunks.append(bytes(value))
            elif hasattr(value, "read"):
                data = value.read()
                chunks.append(data if isinstance(data, bytes)
                              else str(data).encode())
            else:
                chunks.append(str(value).encode())
            chunks.append(b"\r\n")
        chunks.append(("--" + boundary + "--\r\n").encode())
        return (b"".join(chunks),
                "multipart/form-data; boundary=" + boundary)


class StreamReader:
    def __init__(self, data: bytes = b""):
        self._data = data
        self._pos = 0

    async def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            chunk = self._data[self._pos:]
            self._pos = len(self._data)
            return chunk
        chunk = self._data[self._pos:self._pos + n]
        self._pos += len(chunk)
        return chunk

    async def readline(self) -> bytes:
        if self._pos >= len(self._data):
            return b""
        end = self._data.find(b"\n", self._pos)
        if end < 0:
            end = len(self._data)
        else:
            end += 1
        chunk = self._data[self._pos:end]
        self._pos = end
        return chunk

    async def readany(self) -> bytes:
        return await self.read()

    def at_eof(self) -> bool:
        return self._pos >= len(self._data)

    async def iter_any(self) -> Any:
        while self._pos < len(self._data):
            chunk = self._data[self._pos:self._pos + 65536]
            self._pos += len(chunk)
            yield chunk

    async def iter_chunked(self, n: int) -> Any:
        while self._pos < len(self._data):
            chunk = self._data[self._pos:self._pos + n]
            self._pos += len(chunk)
            yield chunk

    async def _lines(self) -> Any:
        while True:
            line = await self.readline()
            if not line:
                break
            yield line

    def __aiter__(self) -> Any:
        return self._lines()

    async def __anext__(self) -> bytes:
        line = await self.readline()
        if not line:
            raise StopAsyncIteration
        return line


class ClientResponse:
    def __init__(self, raw: Any):
        self._raw = raw
        self.status = int(raw.status)
        self.reason = str(raw.reason)
        self.headers = raw.headers
        self.url = str(raw.url)
        self.cookies = {str(pair[0]): str(pair[1])
                        for pair in raw.cookies}
        self.history = [ClientResponse(item)
                        for item in raw.history]
        self.content = StreamReader(raw.body)
        self._body = raw.body
        self._closed = False

    @property
    def ok(self) -> bool:
        return self.status < 400

    @property
    def content_type(self) -> str:
        value = self.headers.get("Content-Type", "")
        return str(value).split(";")[0].strip().lower()

    @property
    def charset(self) -> Any:
        value = str(self.headers.get("Content-Type", ""))
        for part in value.split(";"):
            part = part.strip()
            if part.lower().startswith("charset="):
                return part[8:].strip().strip("\"'")
        return None

    @property
    def content_length(self) -> Any:
        value = self.headers.get("Content-Length")
        if value is None:
            return None
        return int(value)

    async def read(self) -> bytes:
        return self._body

    async def text(self, encoding: Any = None,
                   errors: str = "strict") -> str:
        enc = encoding or self.charset or "utf-8"
        return self._body.decode(str(enc), errors)

    async def json(self, encoding: Any = None,
                   loads: Any = None,
                   content_type: Any = "application/json") -> Any:
        if content_type is not None:
            actual = self.content_type
            if actual and actual != str(content_type) and \
                    not actual.endswith("+json"):
                raise ContentTypeError(
                    status=self.status,
                    message=("Attempt to decode JSON with "
                             "unexpected mimetype: " + actual),
                    headers=self.headers)
        text = str(await self.text(encoding))
        if loads is not None:
            return loads(text)
        return json.loads(text)

    def raise_for_status(self) -> None:
        if self.status >= 400:
            raise ClientResponseError(
                status=self.status, message=self.reason,
                headers=self.headers, history=self.history)

    def release(self) -> None:
        self._closed = True

    def close(self) -> None:
        self._closed = True

    @property
    def closed(self) -> bool:
        return self._closed

    async def __aenter__(self) -> Any:
        return self

    async def __aexit__(self, *args: Any) -> bool:
        self.close()
        return False

    def __repr__(self) -> str:
        return ("<ClientResponse(" + self.url + ") [" +
                str(self.status) + " " + self.reason + "]>")


class _RequestContextManager:
    def __init__(self, coro_factory: Any):
        self._factory = coro_factory
        self._resp: Any = None

    async def __aenter__(self) -> Any:
        self._resp = await self._factory()
        return self._resp

    async def __aexit__(self, *args: Any) -> bool:
        if self._resp is not None:
            self._resp.close()
        return False

    def __await__(self) -> Any:
        return self._factory().__await__()


class TraceConfig:
    def __init__(self, *args: Any, **kwargs: Any):
        pass


class ClientSession:
    def __init__(self, base_url: Any = None,
                 headers: Any = None, cookies: Any = None,
                 timeout: Any = None, connector: Any = None,
                 cookie_jar: Any = None, trust_env: bool = False,
                 raise_for_status: bool = False,
                 skip_auto_headers: Any = None,
                 auto_decompress: bool = True,
                 connector_owner: bool = True,
                 response_class: Any = None,
                 trace_configs: Any = None,
                 proxy: Any = None, **kwargs: Any):
        self._base_url = str(base_url) if base_url else ""
        self._headers = headers
        self._cookies: dict[str, str] = {}
        if cookies and hasattr(cookies, "items"):
            for key, value in cookies.items():
                self._cookies[str(key)] = str(value)
        self._timeout = timeout
        self._connector = connector
        self._cookie_jar = cookie_jar
        self._raise_for_status = raise_for_status
        self._proxy = proxy
        self._closed = False

    @property
    def closed(self) -> bool:
        return self._closed

    @property
    def cookie_jar(self) -> Any:
        return self._cookie_jar

    async def __aenter__(self) -> Any:
        return self

    async def __aexit__(self, *args: Any) -> bool:
        await self.close()
        return False

    async def close(self) -> None:
        self._closed = True
        if self._connector is not None and \
                hasattr(self._connector, "close"):
            await self._connector.close()

    async def _request(self, method: str, url: str,
                       **kwargs: Any) -> Any:
        if self._closed:
            raise RuntimeError("Session is closed")
        full_url = _core.join_url(self._base_url, str(url))
        params = kwargs.get("params")
        if params:
            encoded = _core.encode_params(params)
            if encoded:
                sep = "&" if "?" in full_url else "?"
                full_url = full_url + sep + encoded
        headers = _core.merge_headers(
            self._headers, kwargs.get("headers"))
        body: Any = None
        data = kwargs.get("data")
        json_data = kwargs.get("json")
        if json_data is not None:
            body = json.dumps(json_data).encode()
            if headers.get("Content-Type") is None:
                headers["Content-Type"] = "application/json"
        elif data is not None:
            if isinstance(data, FormData):
                body, content_type = data._encode()
                if headers.get("Content-Type") is None:
                    headers["Content-Type"] = content_type
            elif isinstance(data, (bytes, bytearray)):
                body = bytes(data)
            elif isinstance(data, str):
                body = data.encode()
            elif hasattr(data, "items"):
                body = _core.encode_params(data).encode()
                if headers.get("Content-Type") is None:
                    headers["Content-Type"] = \
                        "application/x-www-form-urlencoded"
            elif hasattr(data, "read"):
                raw_data = data.read()
                body = raw_data if isinstance(raw_data, bytes) \
                    else str(raw_data).encode()
            else:
                body = str(data).encode()
        cookies = dict(self._cookies)
        extra_cookies = kwargs.get("cookies")
        if extra_cookies and hasattr(extra_cookies, "items"):
            for key, value in extra_cookies.items():
                cookies[str(key)] = str(value)
        timeout = kwargs.get("timeout", self._timeout)
        proxy = kwargs.get("proxy", self._proxy)
        allow_redirects = kwargs.get("allow_redirects", True)
        max_redirects = int(kwargs.get("max_redirects", 30))
        try:
            raw = _core.fetch(
                method, full_url, headers=headers, body=body,
                timeout=_timeout_value(timeout),
                allow_redirects=bool(allow_redirects),
                max_redirects=max_redirects, proxy=proxy,
                cookies=cookies)
        except _core.TlsError as exc:
            raise ClientConnectorError(str(exc))
        except _core.TimeoutErr as exc:
            raise ServerTimeoutError(str(exc))
        except _core.RedirectError as exc:
            raise TooManyRedirects(str(exc), exc.history)
        except _core.ConnError as exc:
            raise ClientConnectorError(str(exc))
        # Real aiohttp CookieJar(unsafe=False) rejects cookies
        # for IP-address hosts.
        host_part = full_url.split("://", 1)[-1].split("/")[0]
        host_part = host_part.split("@")[-1].split(":")[0]
        unsafe = bool(getattr(self._cookie_jar, "_unsafe", False))
        is_ip = all(ch.isdigit() or ch == "." for ch in host_part)
        if unsafe or not is_ip:
            for pair in raw.cookies:
                self._cookies[str(pair[0])] = str(pair[1])
        if self._cookie_jar is not None and \
                hasattr(self._cookie_jar, "update_cookies"):
            self._cookie_jar.update_cookies(
                {str(pair[0]): str(pair[1])
                 for pair in raw.cookies})
        resp = ClientResponse(raw)
        if kwargs.get("raise_for_status",
                      self._raise_for_status):
            resp.raise_for_status()
        return resp

    def request(self, method: str, url: str,
                **kwargs: Any) -> Any:
        async def _coro() -> Any:
            return await self._request(method, url, **kwargs)
        return _RequestContextManager(_coro)

    def get(self, url: str, **kwargs: Any) -> Any:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> Any:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> Any:
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> Any:
        return self.request("DELETE", url, **kwargs)

    def head(self, url: str, **kwargs: Any) -> Any:
        return self.request("HEAD", url, **kwargs)

    def patch(self, url: str, **kwargs: Any) -> Any:
        return self.request("PATCH", url, **kwargs)

    def options(self, url: str, **kwargs: Any) -> Any:
        return self.request("OPTIONS", url, **kwargs)

    def ws_connect(self, url: str, **kwargs: Any) -> Any:
        raise ClientError(
            "pyaot aiohttp: WebSocket client is not supported "
            "in the standalone runtime (use --ffi)")


# Names g4f imports that are server-side in real aiohttp; the
# shim provides importable placeholders that raise on use.
class StreamResponse:
    def __init__(self, *args: Any, **kwargs: Any):
        raise NotImplementedError(
            "pyaot aiohttp: server side (StreamResponse) is "
            "not implemented; use --ffi")


class StreamSession(ClientSession):
    pass
'''

_AIOHTTP_WEB = r'''
# aiohttp.web stub (embedded pyaot shim): server side is not
# implemented standalone; names exist so imports compile and
# raise NotImplementedError on use.  Use --ffi for real aiohttp.
from typing import Any


def _unsupported(name: str) -> Any:
    raise NotImplementedError(
        "pyaot aiohttp.web: " + name + " is not implemented "
        "in the standalone runtime (use --ffi)")


class Application:
    def __init__(self, *args: Any, **kwargs: Any):
        _unsupported("Application")


class Response:
    def __init__(self, *args: Any, **kwargs: Any):
        _unsupported("Response")


class StreamResponse:
    def __init__(self, *args: Any, **kwargs: Any):
        _unsupported("StreamResponse")


class Request:
    pass


def run_app(*args: Any, **kwargs: Any) -> Any:
    return _unsupported("run_app")


class RouteTableDef:
    def __init__(self, *args: Any, **kwargs: Any):
        _unsupported("RouteTableDef")
'''

_REQUESTS = r'''
# requests client subset (embedded pyaot shim, standalone only;
# under --ffi the real requests package is used).
#
# get/post/put/delete/head/patch/options/request, Session with
# headers/cookies/params/auth, Response status_code/reason/
# headers/content/text/json/ok/url/history/cookies,
# raise_for_status, iter_content/iter_lines, data/json/files
# bodies, params, auth, timeout, proxies (http), redirects.
# Limits: real HTTP only -- https:// raises SSLError (no TLS
# in the standalone runtime; use --ffi); bodies are fully
# buffered (stream=True still buffers; iter_* iterate the
# buffer); no connection pooling.
import base64
import json
from typing import Any

import _pyaot_httpcore as _core

__version__ = "2.0-pyaot"


class RequestException(IOError):
    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args)
        self.response = kwargs.get("response")
        self.request = kwargs.get("request")


class InvalidJSONError(RequestException):
    pass


class JSONDecodeError(InvalidJSONError, ValueError):
    pass


class HTTPError(RequestException):
    pass


class ConnectionError(RequestException):
    pass


class ProxyError(ConnectionError):
    pass


class SSLError(ConnectionError):
    pass


class Timeout(RequestException):
    pass


class ConnectTimeout(ConnectionError, Timeout):
    pass


class ReadTimeout(Timeout):
    pass


class URLRequired(RequestException):
    pass


class TooManyRedirects(RequestException):
    pass


class MissingSchema(RequestException, ValueError):
    pass


class InvalidSchema(RequestException, ValueError):
    pass


class InvalidURL(RequestException, ValueError):
    pass


class InvalidHeader(RequestException, ValueError):
    pass


class ChunkedEncodingError(RequestException):
    pass


class ContentDecodingError(RequestException):
    pass


class StreamConsumedError(RequestException, TypeError):
    pass


class RetryError(RequestException):
    pass


class UnrewindableBodyError(RequestException):
    pass


class _Codes:
    def __getattr__(self, name: str) -> Any:
        table = {"ok": 200, "created": 201, "accepted": 202,
                 "no_content": 204, "moved_permanently": 301,
                 "found": 302, "see_other": 303,
                 "not_modified": 304, "temporary_redirect": 307,
                 "permanent_redirect": 308, "bad_request": 400,
                 "unauthorized": 401, "forbidden": 403,
                 "not_found": 404, "method_not_allowed": 405,
                 "not_acceptable": 406, "request_timeout": 408,
                 "conflict": 409, "gone": 410,
                 "unprocessable_entity": 422,
                 "too_many_requests": 429,
                 "internal_server_error": 500,
                 "not_implemented": 501, "bad_gateway": 502,
                 "service_unavailable": 503,
                 "gateway_timeout": 504}
        if name in table:
            return table[name]
        raise AttributeError(name)


codes = _Codes()


class CaseInsensitiveDict(_core.CIMultiDict):
    pass


class Response:
    def __init__(self, raw: Any = None):
        self._raw = raw
        if raw is None:
            self.status_code = 0
            self.reason = ""
            self.headers = CaseInsensitiveDict()
            self._content: bytes = b""
            self.url = ""
            self.history: list[Any] = []
            self.cookies: dict[str, str] = {}
        else:
            self.status_code = int(raw.status)
            self.reason = str(raw.reason)
            self.headers = CaseInsensitiveDict(raw.headers._pairs)
            self._content: bytes = bytes(raw.body)
            self.url = str(raw.url)
            self.history = [Response(item) for item in raw.history]
            self.cookies = {str(pair[0]): str(pair[1])
                            for pair in raw.cookies}
        self.encoding: Any = None
        self.request: Any = None
        self._closed = False

    @property
    def ok(self) -> bool:
        return self.status_code < 400

    @property
    def content(self) -> bytes:
        return self._content

    @property
    def apparent_encoding(self) -> str:
        return self.encoding or "utf-8"

    @property
    def text(self) -> str:
        enc = self.encoding
        if not enc:
            ctype = str(self.headers.get("Content-Type", ""))
            for part in ctype.split(";"):
                part = part.strip()
                if part.lower().startswith("charset="):
                    enc = part[8:].strip().strip("\"'")
        return self._content.decode(str(enc or "utf-8"),
                                     "replace")

    def json(self, **kwargs: Any) -> Any:
        try:
            return json.loads(str(self.text))
        except ValueError as exc:
            raise JSONDecodeError(str(exc))

    def raise_for_status(self) -> None:
        if 400 <= self.status_code < 500:
            raise HTTPError(
                str(self.status_code) + " Client Error: " +
                self.reason + " for url: " + self.url,
                response=self)
        if 500 <= self.status_code < 600:
            raise HTTPError(
                str(self.status_code) + " Server Error: " +
                self.reason + " for url: " + self.url,
                response=self)

    def iter_content(self, chunk_size: int = 8192,
                     decode_unicode: bool = False) -> list:
        # List, not a generator (documented shim deviation).
        chunks: list = []
        pos = 0
        while pos < len(self._content):
            end = pos + int(chunk_size)
            if end > len(self._content):
                end = len(self._content)
            chunk = bytes([self._content[i]
                           for i in range(pos, end)])
            pos = end
            if decode_unicode:
                chunks.append(chunk.decode("utf-8", "replace"))
            else:
                chunks.append(chunk)
        return chunks

    def iter_lines(self, chunk_size: int = 512,
                   decode_unicode: bool = False,
                   delimiter: Any = None) -> Any:
        sep: bytes = b"\n"
        if delimiter is not None:
            sep = bytes(delimiter)
        lines = self._content.split(sep)
        if lines and lines[-1] == b"":
            lines = lines[:-1]
        if decode_unicode:
            return [line.decode("utf-8", "replace")
                    for line in lines]
        return lines

    def close(self) -> None:
        self._closed = True

    def __enter__(self) -> Any:
        return self

    def __exit__(self, *args: Any) -> bool:
        self.close()
        return False

    def __bool__(self) -> bool:
        return self.ok

    def __repr__(self) -> str:
        return "<Response [" + str(self.status_code) + "]>"


class PreparedRequest:
    def __init__(self, method: str = "", url: str = "",
                 headers: Any = None, body: Any = None):
        self.method = method
        self.url = url
        self.headers = headers
        self.body = body


class Request:
    def __init__(self, method: Any = None, url: Any = None,
                 headers: Any = None, files: Any = None,
                 data: Any = None, params: Any = None,
                 auth: Any = None, cookies: Any = None,
                 hooks: Any = None, json: Any = None):
        self.method = method
        self.url = url
        self.headers = headers
        self.data = data
        self.json = json
        self.params = params
        self.auth = auth
        self.cookies = cookies
        self.files = files

    def prepare(self) -> Any:
        return PreparedRequest(str(self.method), str(self.url),
                               self.headers, self.data)


def _encode_body(data: Any, json_data: Any, files: Any,
                 headers: Any) -> Any:
    if json_data is not None:
        if headers.get("Content-Type") is None:
            headers["Content-Type"] = "application/json"
        return json.dumps(json_data).encode()
    if files:
        boundary = "----pyaotRequestsBoundary7MA4YWxkTrZu0gW"
        chunks: list[Any] = []
        fields: list[Any] = []
        if data and hasattr(data, "items"):
            for key, value in data.items():
                fields.append((str(key), value, None, None))
        file_items: Any = []
        if hasattr(files, "items"):
            file_items = list(files.items())
        else:
            file_items = list(files)
        for item in file_items:
            name = str(item[0])
            value = item[1]
            filename = None
            content = value
            content_type = None
            if isinstance(value, (list, tuple)):
                if len(value) >= 1:
                    filename = value[0]
                if len(value) >= 2:
                    content = value[1]
                if len(value) >= 3:
                    content_type = value[2]
            fields.append((name, content, filename, content_type))
        for field in fields:
            head = ("--" + boundary + "\r\n"
                    "Content-Disposition: form-data; name=\"" +
                    field[0] + "\"")
            if field[2] is not None:
                head += "; filename=\"" + str(field[2]) + "\""
            head += "\r\n"
            if field[3]:
                head += "Content-Type: " + str(field[3]) + "\r\n"
            head += "\r\n"
            chunks.append(head.encode())
            value = field[1]
            if isinstance(value, (bytes, bytearray)):
                chunks.append(bytes(value))
            elif hasattr(value, "read"):
                raw_data = value.read()
                chunks.append(raw_data
                              if isinstance(raw_data, bytes)
                              else str(raw_data).encode())
            else:
                chunks.append(str(value).encode())
            chunks.append(b"\r\n")
        chunks.append(("--" + boundary + "--\r\n").encode())
        if headers.get("Content-Type") is None:
            headers["Content-Type"] = \
                "multipart/form-data; boundary=" + boundary
        return b"".join(chunks)
    if data is None:
        return None
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    if isinstance(data, str):
        return data.encode()
    if hasattr(data, "items") or isinstance(data, (list, tuple)):
        if headers.get("Content-Type") is None:
            headers["Content-Type"] = \
                "application/x-www-form-urlencoded"
        return _core.encode_params(data).encode()
    if hasattr(data, "read"):
        raw_data = data.read()
        return raw_data if isinstance(raw_data, bytes) \
            else str(raw_data).encode()
    return str(data).encode()


class Session:
    def __init__(self) -> None:
        self.headers = CaseInsensitiveDict([
            ("User-Agent", "python-requests-pyaot"),
            ("Accept-Encoding", "gzip"),
            ("Accept", "*/*"),
            ("Connection", "keep-alive")])
        self.cookies: dict[str, str] = {}
        self.params: Any = {}
        self.auth: Any = None
        self.proxies: Any = {}
        self.verify: Any = True
        self.cert: Any = None
        self.max_redirects = 30
        self.trust_env = True

    def __enter__(self) -> Any:
        return self

    def __exit__(self, *args: Any) -> bool:
        self.close()
        return False

    def close(self) -> None:
        pass

    def request(self, method: str, url: str,
                **kwargs: Any) -> Any:
        params = kwargs.get("params", self.params)
        full_url = str(url)
        if params:
            encoded = _core.encode_params(params)
            if encoded:
                sep = "&" if "?" in full_url else "?"
                full_url = full_url + sep + encoded
        if "://" not in full_url:
            raise MissingSchema(
                "Invalid URL " + repr(full_url) +
                ": No scheme supplied. Perhaps you meant "
                "https://" + full_url + "?")
        headers = _core.merge_headers(
            self.headers, kwargs.get("headers"))
        body = _encode_body(kwargs.get("data"),
                            kwargs.get("json"),
                            kwargs.get("files"), headers)
        auth = kwargs.get("auth", self.auth)
        if auth is not None and \
                headers.get("Authorization") is None:
            if isinstance(auth, (list, tuple)) and len(auth) == 2:
                token = base64.b64encode(
                    (str(auth[0]) + ":" +
                     str(auth[1])).encode()).decode()
                headers["Authorization"] = "Basic " + token
        cookies = dict(self.cookies)
        extra = kwargs.get("cookies")
        if extra and hasattr(extra, "items"):
            for key, value in extra.items():
                cookies[str(key)] = str(value)
        timeout = kwargs.get("timeout")
        if isinstance(timeout, (list, tuple)):
            timeout = timeout[1] if len(timeout) > 1 \
                else timeout[0]
        proxies = kwargs.get("proxies", self.proxies)
        proxy = None
        if proxies and hasattr(proxies, "get"):
            scheme = full_url.split("://")[0]
            proxy = proxies.get(scheme) or proxies.get("http")
        allow_redirects = kwargs.get("allow_redirects", True)
        try:
            raw = _core.fetch(
                method, full_url, headers=headers, body=body,
                timeout=timeout,
                allow_redirects=bool(allow_redirects),
                max_redirects=int(self.max_redirects),
                proxy=proxy, cookies=cookies)
        except _core.TlsError as exc:
            raise SSLError(str(exc))
        except _core.TimeoutErr as exc:
            raise ReadTimeout(str(exc))
        except _core.RedirectError as exc:
            raise TooManyRedirects(str(exc))
        except _core.ConnError as exc:
            raise ConnectionError(str(exc))
        for pair in raw.cookies:
            self.cookies[str(pair[0])] = str(pair[1])
        resp = Response(raw)
        resp.request = PreparedRequest(method.upper(), full_url,
                                       headers, body)
        return resp

    def get(self, url: str, **kwargs: Any) -> Any:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> Any:
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> Any:
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> Any:
        return self.request("DELETE", url, **kwargs)

    def head(self, url: str, **kwargs: Any) -> Any:
        if "allow_redirects" not in kwargs:
            kwargs["allow_redirects"] = False
        return self.request("HEAD", url, **kwargs)

    def patch(self, url: str, **kwargs: Any) -> Any:
        return self.request("PATCH", url, **kwargs)

    def options(self, url: str, **kwargs: Any) -> Any:
        return self.request("OPTIONS", url, **kwargs)


def request(method: str, url: str, **kwargs: Any) -> Any:
    session = Session()
    return session.request(method, url, **kwargs)


def get(url: str, **kwargs: Any) -> Any:
    return request("GET", url, **kwargs)


def post(url: str, **kwargs: Any) -> Any:
    return request("POST", url, **kwargs)


def put(url: str, **kwargs: Any) -> Any:
    return request("PUT", url, **kwargs)


def delete(url: str, **kwargs: Any) -> Any:
    return request("DELETE", url, **kwargs)


def head(url: str, **kwargs: Any) -> Any:
    if "allow_redirects" not in kwargs:
        kwargs["allow_redirects"] = False
    return request("HEAD", url, **kwargs)


def patch(url: str, **kwargs: Any) -> Any:
    return request("PATCH", url, **kwargs)


def options(url: str, **kwargs: Any) -> Any:
    return request("OPTIONS", url, **kwargs)
'''

_REQUESTS_EXCEPTIONS = r'''
# requests.exceptions (embedded pyaot shim): re-exports the
# exception classes defined in the requests shim so identity
# matches requests.RequestException etc.
from requests import (
    ChunkedEncodingError, ConnectTimeout, ConnectionError,
    ContentDecodingError, HTTPError, InvalidHeader,
    InvalidJSONError, InvalidSchema, InvalidURL, JSONDecodeError,
    MissingSchema, ProxyError, ReadTimeout, RequestException,
    RetryError, SSLError, StreamConsumedError, Timeout,
    TooManyRedirects, URLRequired, UnrewindableBodyError)
'''

SHIM_SOURCES = {
    "html": _HTML,
    "html.entities": _HTML_ENTITIES,
    "html.parser": _HTML_PARSER,
    "urllib": _URLLIB,
    "urllib.parse": _URLLIB_PARSE,
    "urllib.error": _URLLIB_ERROR,
    "urllib.request": _URLLIB_REQUEST,
    "io": _IO,
    "string": _STRING,
    "abc": _ABC,
    "logging": _LOGGING,
    "pathlib": _PATHLIB,
    "datetime": _DATETIME,
    "argparse": _ARGPARSE,
    "inspect": _INSPECT,
    "threading": _THREADING,
    "shutil": _SHUTIL,
    "functools": _FUNCTOOLS,
    "contextlib": _CONTEXTLIB,
    "platform": _PLATFORM,
    "binascii": _BINASCII,
    "secrets": _SECRETS,
    "copy": _COPY,
    "types": _TYPES,
    "mimetypes": _MIMETYPES,
    "socket": _SOCKET,
    "subprocess": _SUBPROCESS,
    "http": _HTTP,
    "http.cookies": _HTTP_COOKIES,
    "http.cookiejar": _HTTP_COOKIEJAR,
    "http.client": _HTTP_CLIENT,
    "http.server": _HTTP_SERVER,
    "operator": _OPERATOR,
    "ipaddress": _IPADDRESS,
    "atexit": _ATEXIT,
    "importlib": _IMPORTLIB,
    "importlib.util": _IMPORTLIB_UTIL,
    "importlib.metadata": _IMPORTLIB_METADATA,
    "importlib.resources": _IMPORTLIB_RESOURCES,
    "importlib.abc": _IMPORTLIB_ABC,
    "weakref": _WEAKREF,
    "webbrowser": _WEBBROWSER,
    "hmac": _HMAC,
    "shlex": _SHLEX,
    "traceback": _TRACEBACK,
    "collections": _COLLECTIONS,
    "collections.abc": _COLLECTIONS_ABC,
    "tempfile": _TEMPFILE,
    "email": _EMAIL,
    "email.utils": _EMAIL_UTILS,
    "email.message": _EMAIL_MESSAGE,
    "concurrent": _CONCURRENT,
    "concurrent.futures": _CONCURRENT_FUTURES,
    "xml": _XML,
    "xml.etree": _XML_ETREE,
    "xml.etree.ElementTree": _XML_ETREE_ELEMENTTREE,
    "fnmatch": _FNMATCH,
    "posixpath": _POSIXPATH,
    "zlib": _ZLIB,
    "gzip": _GZIP,
    "zipfile": _ZIPFILE,
    "difflib": _DIFFLIB,
    "_pyaot_httpcore": _HTTPCORE,
    "aiohttp": _AIOHTTP,
    "aiohttp.web": _AIOHTTP_WEB,
    "requests": _REQUESTS,
    "requests.exceptions": _REQUESTS_EXCEPTIONS,
    "_pyaot_builtin_bases": _BUILTIN_BASES,
}

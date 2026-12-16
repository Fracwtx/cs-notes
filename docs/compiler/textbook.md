# 原书目录与页码

Keith D. Cooper、Linda Torczon 著，*Engineering a Compiler*，第三版，Morgan Kaufmann，2023，ISBN 978-0-12-815412-0。按 PDF 第 7–15 页的纸本目录提取和校正空格。前置页沿用罗马数字。正文、附录和书末索引的 PDF 页序从 1 起算，等于印刷页加 26。

[重构目录](./index.md) · [知识清单](./coverage.md) · [图号索引](./figures.md)

## 卷首

- About the Authors （xvii）
- About the Cover （xix）
- Preface （xxi）

## CHAPTER 1 Overview of Compilation

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 1 Overview of Compilation | 1 | 27 |
| 1.1 Introduction | 1 | 27 |
| 1.2 Compiler Structure | 7 | 33 |
| 1.3 Overview of Translation | 11 | 37 |
| 1.3.1 The Front End | 11 | 37 |
| 1.3.2 The Optimizer | 15 | 41 |
| 1.3.3 The Back End | 18 | 44 |
| 1.4 Engineering | 22 | 48 |
| 1.5 Summary and Perspective | 24 | 50 |
| Chapter Notes | 25 | 51 |
| Exercises | 26 | 52 |

## CHAPTER 2 Scanners

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 2 Scanners | 27 | 53 |
| 2.1 Introduction | 27 | 53 |
| 2.2 Recognizing Words | 30 | 56 |
| 2.2.1 A Formalism for Recognizers | 32 | 58 |
| 2.2.2 Recognizing More Complex Words | 33 | 59 |
| 2.3 Regular Expressions | 36 | 62 |
| 2.3.1 Formalizing the Notation | 38 | 64 |
| 2.3.2 Examples of Regular Expressions | 39 | 65 |
| 2.3.3 Closure Properties of REs | 42 | 68 |
| 2.4 From Regular Expression to Scanner | 45 | 71 |
| 2.4.1 Nondeterministic Finite Automata | 45 | 71 |
| 2.4.2 RE to NFA: Thompson’s Construction | 48 | 74 |
| 2.4.3 NFA to DFA: The Subset Construction | 49 | 75 |
| 2.4.4 DFA to Minimal DFA | 54 | 80 |
| 2.4.5 Using a DFA as a Scanner | 59 | 85 |
| 2.5 Implementing Scanners | 63 | 89 |
| 2.5.1 Table-Driven Scanners | 63 | 89 |
| 2.5.2 Direct-Coded Scanners | 67 | 93 |
| 2.5.3 Hand-Coded Scanners | 69 | 95 |
| 2.5.4 Practical Implementation Issues | 70 | 96 |
| 2.6 Advanced Topics | 75 | 101 |
| 2.6.1 DFA to Regular Expression | 75 | 101 |
| 2.6.2 Closure-Free Regular Expressions | 77 | 103 |
| 2.6.3 An Alternative DFA Minimization Algorithm | 78 | 104 |
| 2.7 Summary and Perspective | 80 | 106 |
| Chapter Notes | 80 | 106 |
| Exercises | 82 | 108 |

## CHAPTER 3 Parsers

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 3 Parsers | 85 | 111 |
| 3.1 Introduction | 85 | 111 |
| 3.2 Expressing Syntax | 87 | 113 |
| 3.2.1 Why Not Use Regular Expressions? | 87 | 113 |
| 3.2.2 Context-Free Grammars | 88 | 114 |
| 3.2.3 More Complex Examples | 91 | 117 |
| 3.2.4 Encoding Meaning into Structure | 95 | 121 |
| 3.2.5 Discovering a Derivation for an Input String | 98 | 124 |
| 3.3 Top-Down Parsing | 99 | 125 |
| 3.3.1 Transforming a Grammar | 101 | 127 |
| 3.3.2 Top-Down Recursive-Descent Parsers | 112 | 138 |
| 3.3.3 Table-Driven LL(1) Parsers | 114 | 140 |
| 3.4 Bottom-Up Parsing | 118 | 144 |
| 3.4.1 The LR(1) Parsing Algorithm | 122 | 148 |
| 3.4.2 Building LR(1) Tables | 128 | 154 |
| 3.4.3 Errors in the Table Construction | 138 | 164 |
| 3.5 Practical Issues | 142 | 168 |
| 3.5.1 Error Recovery | 142 | 168 |
| 3.5.2 Unary Operators | 143 | 169 |
| 3.5.3 Handling Context-Sensitive Ambiguity | 144 | 170 |
| 3.6 Advanced Topics | 146 | 172 |
| 3.6.1 Optimizing a Grammar | 146 | 172 |
| 3.6.2 Reducing the Size of LR(1) Tables | 149 | 175 |
| 3.7 Summary and Perspective | 153 | 179 |
| Chapter Notes | 154 | 180 |
| Exercises | 155 | 181 |

## CHAPTER 4 Intermediate Representations

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 4 Intermediate Representations | 159 | 185 |
| 4.1 Introduction | 159 | 185 |
| 4.2 An IR Taxonomy | 162 | 188 |
| 4.3 Graphical IRs | 166 | 192 |
| 4.3.1 Syntax-Related Trees | 166 | 192 |
| 4.3.2 Graphs | 170 | 196 |
| 4.4 Linear IRs | 175 | 201 |
| 4.4.1 Stack-Machine Code | 176 | 202 |
| 4.4.2 Three-Address Code | 177 | 203 |
| 4.4.3 Representing Linear Codes | 178 | 204 |
| 4.4.4 Building the CFG from Linear Code | 180 | 206 |
| 4.5 Symbol Tables | 183 | 209 |
| 4.5.1 Name Resolution | 184 | 210 |
| 4.5.2 Table Implementation | 187 | 213 |
| 4.6 Name Spaces | 189 | 215 |
| 4.6.1 Name Spaces in the IR | 190 | 216 |
| 4.6.2 Static Single-Assignment Form | 193 | 219 |
| 4.7 Placement of Values in Memory | 197 | 223 |
| 4.7.1 Memory Models | 197 | 223 |
| 4.7.2 Keeping Values in Registers | 199 | 225 |
| 4.7.3 Assigning Values to Data Areas | 200 | 226 |
| 4.8 Summary and Perspective | 203 | 229 |
| Chapter Notes | 204 | 230 |
| Exercises | 204 | 230 |

## CHAPTER 5 Syntax-Driven Translation

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 5 Syntax-Driven Translation | 209 | 235 |
| 5.1 Introduction | 209 | 235 |
| 5.2 Background | 211 | 237 |
| 5.3 Syntax-Driven Translation | 213 | 239 |
| 5.3.1 A First Example | 213 | 239 |
| 5.3.2 Translating Expressions | 217 | 243 |
| 5.3.3 Translating Control-Flow Statements | 224 | 250 |
| 5.4 Modeling the Naming Environment | 227 | 253 |
| 5.4.1 Lexical Hierarchies | 227 | 253 |
| 5.4.2 Inheritance Hierarchies | 233 | 259 |
| 5.4.3 Visibility | 237 | 263 |
| 5.4.4 Performing Compile-Time Name Resolution | 238 | 264 |
| 5.5 Type Information | 239 | 265 |
| 5.5.1 Uses for Types in Translation | 240 | 266 |
| 5.5.2 Components of a Type System | 242 | 268 |
| 5.5.3 Type Inference for Expressions | 247 | 273 |
| 5.6 Storage Layout | 251 | 277 |
| 5.6.1 Storage Classes and Data Areas | 251 | 277 |
| 5.6.2 Layout Within a Virtual Address Space | 253 | 279 |
| 5.6.3 Storage Assignment | 255 | 281 |
| 5.6.4 Fitting Storage Assignment into Translation | 260 | 286 |
| 5.6.5 Alignment Restrictions and Padding | 260 | 286 |
| 5.7 Advanced Topics | 262 | 288 |
| 5.7.1 Grammar Structure and Associativity | 262 | 288 |
| 5.7.2 Harder Problems in Type Inference | 265 | 291 |
| 5.7.3 Relative Offsets and Cache Performance | 267 | 293 |
| 5.8 Summary and Perspective | 269 | 295 |
| Chapter Notes | 270 | 296 |
| Exercises | 270 | 296 |

## CHAPTER 6 Implementing Procedures

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 6 Implementing Procedures | 275 | 301 |
| 6.1 Introduction | 275 | 301 |
| 6.2 Background | 278 | 304 |
| 6.3 Runtime Support for Naming | 282 | 308 |
| 6.3.1 Runtime Support for Algol-Like Languages | 282 | 308 |
| 6.3.2 Runtime Support for Object-Oriented Languages | 288 | 314 |
| 6.4 Passing Values Between Procedures | 293 | 319 |
| 6.4.1 Passing Parameters | 294 | 320 |
| 6.4.2 Returning Values | 296 | 322 |
| 6.4.3 Establishing Addressability for Nonlocal Variables | 298 | 324 |
| 6.5 Standardized Linkages | 304 | 330 |
| 6.6 Advanced Topics | 309 | 335 |
| 6.6.1 Explicit Heap Management | 310 | 336 |
| 6.6.2 Implicit Deallocation | 313 | 339 |
| 6.7 Summary and Perspective | 318 | 344 |
| Chapter Notes | 319 | 345 |
| Exercises | 321 | 347 |

## CHAPTER 7 Code Shape

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 7 Code Shape | 327 | 353 |
| 7.1 Introduction | 327 | 353 |
| 7.2 Arithmetic Operators | 330 | 356 |
| 7.2.1 Function Calls in an Expression | 332 | 358 |
| 7.2.2 Mixed-Type Expressions | 333 | 359 |
| 7.2.3 Reducing Demand for Registers | 335 | 361 |
| 7.3 Access Methods for Values | 337 | 363 |
| 7.3.1 Access Methods for Scalar Variables | 337 | 363 |
| 7.3.2 Access Methods for Aggregates | 340 | 366 |
| 7.3.3 Range Checks | 347 | 373 |
| 7.4 Boolean and Relational Operators | 349 | 375 |
| 7.4.1 Hardware Support for Relational Expressions | 349 | 375 |
| 7.4.2 Variations in Hardware Support | 352 | 378 |
| 7.5 Control-Flow Constructs | 355 | 381 |
| 7.5.1 Conditional Execution | 356 | 382 |
| 7.5.2 Loops and Iteration | 357 | 383 |
| 7.5.3 Case Statements | 362 | 388 |
| 7.6 Operations on Strings | 366 | 392 |
| 7.6.1 String Length | 366 | 392 |
| 7.6.2 String Assignment | 366 | 392 |
| 7.6.3 String Concatenation | 368 | 394 |
| 7.6.4 Optimization of String Operations | 368 | 394 |
| 7.7 Procedure Calls | 369 | 395 |
| 7.7.1 Evaluating Actual Parameters | 370 | 396 |
| 7.7.2 Saving and Restoring Registers | 371 | 397 |
| 7.8 Summary and Perspective | 373 | 399 |
| Chapter Notes | 374 | 400 |
| Exercises | 375 | 401 |

## CHAPTER 8 Introduction to Optimization

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 8 Introduction to Optimization | 379 | 405 |
| 8.1 Introduction | 379 | 405 |
| 8.2 Background | 381 | 407 |
| 8.2.1 Examples | 383 | 409 |
| 8.2.2 Considerations for Optimization | 386 | 412 |
| 8.2.3 Opportunities for Optimization | 390 | 416 |
| 8.3 Scope of Optimization | 391 | 417 |
| 8.4 Local Optimization | 394 | 420 |
| 8.4.1 Local Value Numbering | 395 | 421 |
| 8.4.2 Tree-Height Balancing | 402 | 428 |
| 8.5 Regional Optimization | 411 | 437 |
| 8.5.1 Superlocal Value Numbering | 411 | 437 |
| 8.5.2 Loop Unrolling | 415 | 441 |
| 8.6 Global Optimization | 418 | 444 |
| 8.6.1 Finding Uninitialized Variables with Live Sets | 418 | 444 |
| 8.6.2 Global Code Placement | 424 | 450 |
| 8.7 Interprocedural Optimization | 430 | 456 |
| 8.7.1 Inline Substitution | 431 | 457 |
| 8.7.2 Procedure Placement | 435 | 461 |
| 8.7.3 Pragmatics of Interprocedural Optimization | 439 | 465 |
| 8.8 Summary and Perspective | 442 | 468 |
| Chapter Notes | 443 | 469 |
| Exercises | 444 | 470 |

## CHAPTER 9 Data-Flow Analysis

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 9 Data-Flow Analysis | 449 | 475 |
| 9.1 Introduction | 449 | 475 |
| 9.2 Iterative Data-Flow Analysis | 451 | 477 |
| 9.2.1 Dominance | 452 | 478 |
| 9.2.2 Live-Variable Analysis | 456 | 482 |
| 9.2.3 Limitations on Data-Flow Analysis | 461 | 487 |
| 9.2.4 Other Data-Flow Problems | 463 | 489 |
| 9.3 Static Single-Assignment Form | 469 | 495 |
| 9.3.1 A Naive Method for Building SSA Form | 470 | 496 |
| 9.3.2 Dominance Frontiers | 472 | 498 |
| 9.3.3 Placing φ-Functions | 475 | 501 |
| 9.3.4 Renaming | 479 | 505 |
| 9.3.5 Translation out of SSA Form | 485 | 511 |
| 9.3.6 Using SSA Form | 493 | 519 |
| 9.4 Interprocedural Analysis | 497 | 523 |
| 9.4.1 Call-Graph Construction | 497 | 523 |
| 9.4.2 Interprocedural Constant Propagation | 500 | 526 |
| 9.5 Advanced Topics | 505 | 531 |
| 9.5.1 Structural Data-Flow Analysis and Reducibility | 505 | 531 |
| 9.5.2 Speeding up the Iterative Dominance Framework | 508 | 534 |
| 9.6 Summary and Perspective | 511 | 537 |
| Chapter Notes | 511 | 537 |
| Exercises | 513 | 539 |

## CHAPTER 10 Scalar Optimization

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 10 Scalar Optimization | 517 | 543 |
| 10.1 Introduction | 517 | 543 |
| 10.2 Dead Code Elimination | 521 | 547 |
| 10.2.1 Eliminating Useless Code | 522 | 548 |
| 10.2.2 Eliminating Useless Control Flow | 524 | 550 |
| 10.2.3 Eliminating Unreachable Code | 527 | 553 |
| 10.3 Code Motion | 529 | 555 |
| 10.3.1 Lazy Code Motion | 529 | 555 |
| 10.3.2 Code Hoisting | 537 | 563 |
| 10.4 Specialization | 539 | 565 |
| 10.4.1 Tail-Call Optimization | 539 | 565 |
| 10.4.2 Leaf-Call Optimization | 541 | 567 |
| 10.4.3 Parameter Promotion | 541 | 567 |
| 10.5 Redundancy Elimination | 543 | 569 |
| 10.5.1 Value Identity Versus Name Identity | 543 | 569 |
| 10.5.2 Dominator-Based Value Numbering | 544 | 570 |
| 10.6 Enabling Other Transformations | 548 | 574 |
| 10.6.1 Superblock Cloning | 548 | 574 |
| 10.6.2 Procedure Cloning | 550 | 576 |
| 10.6.3 Loop Unswitching | 550 | 576 |
| 10.6.4 Renaming | 551 | 577 |
| 10.7 Advanced Topics | 553 | 579 |
| 10.7.1 Combining Optimizations | 553 | 579 |
| 10.7.2 Strength Reduction | 558 | 584 |
| 10.7.3 Choosing an Optimization Sequence | 568 | 594 |
| 10.8 Summary and Perspective | 570 | 596 |
| Chapter Notes | 570 | 596 |
| Exercises | 572 | 598 |

## CHAPTER 11 Instruction Selection

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 11 Instruction Selection | 575 | 601 |
| 11.1 Introduction | 575 | 601 |
| 11.2 Background | 579 | 605 |
| 11.2.1 The Impact of ISA Design on Selection | 580 | 606 |
| 11.2.2 Motivating Example | 584 | 610 |
| 11.2.3 Ad-Hoc Matching | 586 | 612 |
| 11.3 Selection via Peephole Optimization | 587 | 613 |
| 11.3.1 Peephole Optimization | 588 | 614 |
| 11.3.2 The Simplifier | 591 | 617 |
| 11.3.3 The Matcher | 594 | 620 |
| 11.4 Selection via Tree-Pattern Matching | 596 | 622 |
| 11.4.1 Representing Trees | 597 | 623 |
| 11.4.2 Rewrite Rules | 597 | 623 |
| 11.4.3 Computing Tilings | 602 | 628 |
| 11.4.4 Tools | 609 | 635 |
| 11.5 Advanced Topics | 611 | 637 |
| 11.5.1 Learning Peephole Patterns | 611 | 637 |
| 11.5.2 Generating Instruction Sequences | 612 | 638 |
| 11.6 Summary and Perspective | 613 | 639 |
| Chapter Notes | 614 | 640 |
| Exercises | 616 | 642 |

## CHAPTER 12 Instruction Scheduling

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 12 Instruction Scheduling | 617 | 643 |
| 12.1 Introduction | 617 | 643 |
| 12.2 Background | 620 | 646 |
| 12.2.1 Architectural Features That Affect Performance | 621 | 647 |
| 12.2.2 The Instruction Scheduling Problem | 624 | 650 |
| 12.3 Local Scheduling | 627 | 653 |
| 12.3.1 The Algorithm | 629 | 655 |
| 12.3.2 Renaming | 629 | 655 |
| 12.3.3 Building the Dependence Graph | 631 | 657 |
| 12.3.4 Computing Priorities | 633 | 659 |
| 12.3.5 List Scheduling | 634 | 660 |
| 12.3.6 Forward Versus Backward List Scheduling | 638 | 664 |
| 12.4 Regional Scheduling | 641 | 667 |
| 12.4.1 Superlocal Scheduling | 642 | 668 |
| 12.4.2 Trace Scheduling | 643 | 669 |
| 12.4.3 Cloning for Context | 646 | 672 |
| 12.5 Advanced Topics | 648 | 674 |
| 12.5.1 The Strategy Behind Software Pipelining | 648 | 674 |
| 12.5.2 An Algorithm for Software Pipelining | 651 | 677 |
| 12.5.3 A Final Example | 656 | 682 |
| 12.6 Summary and Perspective | 657 | 683 |
| Chapter Notes | 658 | 684 |
| Exercises | 659 | 685 |

## CHAPTER 13 Register Allocation

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 13 Register Allocation | 663 | 689 |
| 13.1 Introduction | 663 | 689 |
| 13.2 Background | 665 | 691 |
| 13.2.1 A Name Space for Allocation: Live Ranges | 666 | 692 |
| 13.2.2 Interference | 668 | 694 |
| 13.2.3 Spill Code | 670 | 696 |
| 13.2.4 Register Classes | 671 | 697 |
| 13.3 Local Register Allocation | 674 | 700 |
| 13.3.1 Renaming in the Local Allocator | 675 | 701 |
| 13.3.2 Allocation and Assignment | 677 | 703 |
| 13.4 Global Allocation via Coloring | 682 | 708 |
| 13.4.1 Find Global Live Ranges | 683 | 709 |
| 13.4.2 Build an Interference Graph | 685 | 711 |
| 13.4.3 Coalesce Copy Operations | 687 | 713 |
| 13.4.4 Estimate Global Spill Costs | 689 | 715 |
| 13.4.5 Color the Graph | 691 | 717 |
| 13.4.6 Insert Spill and Restore Code | 694 | 720 |
| 13.4.7 Handling Overlapping Register Classes | 694 | 720 |
| 13.5 Advanced Topics | 699 | 725 |
| 13.5.1 Variations on Coalescing | 699 | 725 |
| 13.5.2 Variations on Spilling | 701 | 727 |
| 13.5.3 Other Forms of Live Ranges | 703 | 729 |
| 13.6 Summary and Perspective | 707 | 733 |
| Chapter Notes | 708 | 734 |
| Exercises | 709 | 735 |

## CHAPTER 14 Runtime Optimization

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| CHAPTER 14 Runtime Optimization | 713 | 739 |
| 14.1 Introduction | 713 | 739 |
| 14.2 Background | 717 | 743 |
| 14.2.1 Execution Model | 718 | 744 |
| 14.2.2 Compilation Triggers | 720 | 746 |
| 14.2.3 Granularity of Optimization | 722 | 748 |
| 14.2.4 Sources of Improvement | 723 | 749 |
| 14.2.5 Building a Runtime Optimizer | 726 | 752 |
| 14.3 Hot-Trace Optimization | 727 | 753 |
| 14.3.1 Flow of Execution | 729 | 755 |
| 14.3.2 Linking Traces | 733 | 759 |
| 14.4 Hot-Method Optimization | 736 | 762 |
| 14.4.1 Hot-Methods in a Mixed-Mode Environment | 736 | 762 |
| 14.4.2 Hot-Methods in a Native-Code Environment | 742 | 768 |
| 14.5 Advanced Topics | 746 | 772 |
| 14.5.1 Levels of Optimization | 746 | 772 |
| 14.5.2 On-Stack Replacement | 747 | 773 |
| 14.5.3 Code Cache Management | 748 | 774 |
| 14.5.4 Managing Changes to the Source Code | 750 | 776 |
| 14.6 Summary and Perspective | 752 | 778 |
| Chapter Notes | 752 | 778 |
| Exercises | 753 | 779 |

## APPENDIX A ILOC

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| APPENDIX A ILOC | 757 | 783 |
| A.1 Introduction | 757 | 783 |
| A.2 Naming Conventions | 759 | 785 |
| A.3 Computational Operations | 759 | 785 |
| A.4 Data Movement Operations | 760 | 786 |
| A.5 Control-Flow Operations | 763 | 789 |
| A.6 Opcode Summary Tables | 766 | 792 |

## APPENDIX B Data Structures

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| APPENDIX B Data Structures | 769 | 795 |
| B.1 Introduction | 769 | 795 |
| B.2 Representing Sets | 770 | 796 |
| B.2.1 Representing Sets as Ordered Lists | 771 | 797 |
| B.2.2 Representing Sets as Bit Vectors | 773 | 799 |
| B.2.3 Representing Sparse Sets | 774 | 800 |
| B.2.4 The Role of Hash Tables | 775 | 801 |
| B.3 IR Implementation | 775 | 801 |
| B.3.1 Graphical Intermediate Representations | 776 | 802 |
| B.3.2 Linear Intermediate Forms | 781 | 807 |
| B.4 Implementing Hash Tables | 783 | 809 |
| B.4.1 Choosing a Hash Function | 783 | 809 |
| B.4.2 Open Hashing | 785 | 811 |
| B.4.3 Open Addressing | 786 | 812 |
| B.4.4 Storing Symbol Records | 788 | 814 |
| B.5 A Flexible Symbol-Table Design | 789 | 815 |
| Appendix Notes | 790 | 816 |

## 书末资料

| 原书条目 | 印刷页 | PDF 页序 |
|---|---:|---:|
| Bibliography | 793 | 819 |
| Index | 815 | 841 |

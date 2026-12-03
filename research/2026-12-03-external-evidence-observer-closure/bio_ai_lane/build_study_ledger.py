"""Construct a bounded, source-located audit; this does not download papers."""
from pathlib import Path
from datetime import datetime, timezone
import json,hashlib
P=Path(__file__).resolve().parent
W=P.parent/'corpus_lane/private/WORKBOOK_ROWS.json'
book=json.loads(W.read_text());header=book['Catalogue'][0]
catalog={r[0]:dict(zip(header,r)) for r in book['Catalogue'][1:]}
entries=[]
def add(id,title,url,doi,refs,depth,finding,use,limit,origin=None,later=None,data=None):
    record={'id':id,'title':title,'primary_url':url,'doi':doi,'web_refs':refs,
        'verification_depth':depth,'primary_finding':finding,'constructive_use_inference':use,
        'claim_limit':limit,'origin':origin or {'type':'new_comparator_found_in_this_pass'},
        'later_development_or_correction':later or 'No comprehensive retraction search asserted; no applicable notice was encountered in the retrieved material.',
        'data_or_code':data,'replicated_here':False}
    if isinstance(origin,str) and origin in catalog:
        c=catalog[origin];record['origin']={'type':'recovered_2026-11-08_catalogue','catalogue_id':origin,
          'source_file':c['Text source'],'lines':[c['Text line start'],c['Text line end']],
          'historical_correction_already_recorded':c['Prior correction'],'historical_status':c['Archive use'],
          'source_association_caveat':c['Match caveat'] or c['Association basis']}
    entries.append(record)

add('BIO01','Cliques of Neurons Bound into Cavities Provide a Missing Link between Structure and Function',
'https://www.frontiersin.org/journals/computational-neuroscience/articles/10.3389/fncom.2017.00048/full','10.3389/fncom.2017.00048',
['turn692357106view0','turn206014736search11'],'Primary full article: definitions, reconstruction, activity and in-vitro comparison read',
'Directed simplices/cavities in reconstructed rat microcircuits relate structural connectivity to stimulus-driven activity. The limited tissue recordings and full reconstructed circuit are different evidence levels.',
'Retain direction and time-resolved activation; evaluate topology against matched rewiring/nulls before calling a layer functionally informative.',
'An n-neuron directed simplex has combinatorial dimension n-1. This is neither a measured extra spatial coordinate nor automatically a TORUS functional layer.',
'BN05','Followed through two 2022 classification studies BIO02/BIO03. These add predictive tasks and disclose limits of earlier clique-only classifiers.')
add('BIO02','Topology of synaptic connectivity constrains neuronal stimulus representation, predicting two complementary coding strategies',
'https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0261702','10.1371/journal.pone.0261702',
['turn447898114view2','turn847140899search0'],'Primary full article: abstract, introduction, data/code, classification interpretation',
'In a detailed simulated microcircuit, connectivity affects low-dimensional stimulus encoding; a connectivity-aware decoder performs better on populations where the conventional activity decoder performs worse.',
'A concrete synergy hypothesis is complementary out-of-sample errors of activity and relation-aware representations, evaluated jointly with equal budgets.',
'These are simulations with specified inputs, not proof that every structural representation improves decoding or that a fourteen-role architecture is unique.',
{'type':'followup_to','id':'BIO01'},data={'data':'https://doi.org/10.5281/zenodo.4748529','code':'https://github.com/BlueBrain/topological_sampling'})
add('BIO03','An application of neighbourhoods in digraphs to the classification of binary dynamics',
'https://pmc.ncbi.nlm.nih.gov/articles/PMC9208003/','10.1162/netn_a_00228',
['turn847140899search2'],'Primary indexed article: abstract, motivation, split and limitations',
'Earlier clique-based feature approaches gave unsatisfactory classification. Neighbourhood-level features with SVMs reached reported maxima of88% on Blue Brain simulated data and81% on NEST random-network data, using60/40 train/test.',
'Preserve the later repair: choose a functional unit large enough to carry distributed information; compare matched degree/topology controls and held-out stimuli.',
'Reported maxima are paper results, not reruns here. Random networks also working means the method is not specific evidence for TORUS biology.',
{'type':'followup_to','id':'BIO01'})
add('BIO04','High-Dimensional Brain: A Tool for Encoding and Rapid Learning of Memories by Single Neurons',
'https://pubmed.ncbi.nlm.nih.gov/29556797/','10.1007/s11538-018-0415-5',
['turn564620621search3'],'Primary indexed abstract and publication identity',
'Stochastic separation and concentration-of-measure arguments support selectivity and associative learning in a high-dimensional functional neuron model.',
'Use as a non-TORUS classification baseline; high input dimension can help separability even without special ensemble organization.',
'This mathematical study is distinct from Blue Brain simplicial topology and supplies no m=82 basin or14-layer selection.',
'BN01','Published online2018; journal issue2019. The November catalogue already separated this source from Blue Brain; this pass preserves that correction.')
add('BIO05','Neural representation of action symbols in primate frontal cortex',
'https://www.nature.com/articles/s41586-026-10297-x','10.1038/s41586-026-10297-x',
['turn113210265search0','turn206014736search0'],'Primary indexed abstract, discussion caveat, data statement and change history',
'Macaque drawing-like actions and ventral premotor population activity show motor invariance, categorical organization and recombination into new sequences.',
'Functional correspondence should transfer an operation across irrelevant motor/implementation changes and compose it in held-out sequences.',
'The paper distinguishes these action symbols from richer recursive syntax and abstract symbolic reasoning; this is not an AGI or observer-state proof.',
'BN02','Publisher update12June2026 added a missing peer-review report; retrieved notice did not change scientific findings.',
{'data_and_code':'https://figshare.com/s/05da05cd28329d618b94'})
add('BIO06','Human hippocampal ripples coordinate planning sequences and compositional representations in neocortex',
'https://www.nature.com/articles/s41593-026-02291-3','10.1038/s41593-026-02291-3',
['turn113210265search1'],'Primary indexed abstract and data/code statements',
'Intracranial recordings from28 patients performing two compositional tasks relate hippocampal ripple/replay periods to updates of prefrontal representations and efficient inference.',
'Test event-locked ordering, cross-module coordination and generalization of composed subproblems, not just aggregate task scores.',
'Recordings and statistical relationships do not establish the specific TORUS mechanism or a causal benefit of inserting an artificial ripple-like clock.',
'BN03',data={'data':'https://doi.org/10.5281/zenodo.14233187','code':'https://github.com/liulab-repository/ripple-compositional-inference'})
add('BIO07','Distinguishing externally from saccade-induced motion in visual cortex',
'https://www.nature.com/articles/s41586-022-05196-w','10.1038/s41586-022-05196-w',
['turn113210265search6'],'Primary indexed abstract and exact title/DOI',
'Mouse V1 differentiates external and eye-movement-induced retinal motion through integration of visual input and nonvisual pulvinar input.',
'The same apparent sensory change can require different causal classifications depending on internal action/context. An observer contract should carry that context.',
'Specific neural source discrimination is not evidence that an observer creates the external physical scene.',
'BN07')
add('BIO08','A geometry aware framework enhances noninvasive mapping of whole human brain dynamics',
'https://arxiv.org/abs/2604.25592','10.48550/arXiv.2604.25592',
['turn860727671view0'],'Author preprint abstract and version history; HTML attempted',
'Individual cortical eigenmodes constrain neural source reconstruction, with reported validation against several simulated and biological recording settings.',
'Geometry can be an explicit prior whose reconstruction gain is measured against competing priors and independent observations.',
'The claimed compact representation uses hundreds of geometric modes, not a canonical14. It remains a preprint in the retrieved record; clinical performance was not audited.',
{'type':'root_recovered_prior_chat_lead','identifier':'arXiv2604.25592'},'v1 submitted28April2026; no later revision displayed in retrieved record.')
add('BIO09','Robust model-based analysis of single-particle tracking experiments with Spot-On',
'https://pubmed.ncbi.nlm.nih.gov/29300163/','10.7554/eLife.33125',
['turn474310242search2','turn474310242search7'],'Primary abstract and author PDF opening; project CTCF README recovered at pinned commit',
'Spot-On models pooled tracking displacements while correcting observation biases including defocalization; the study also validates stroboscopic tracking.',
'A faithful observer mapping must include detection, tracking and blur/selection mechanisms. The existing two-cell project comparison is a limited displacement reanalysis.',
'The project mixture gain does not infer switching, physical bound fraction, two literal states, or the LDH reaction pathway.',
{'type':'existing_project_reanalysis','path':'research/2026-11-23-functional-validation/research/ctcf_reanalysis/README.md','commit':'8845b57c75677838a49e33b07c93df2357ca237f'},
'Later anisotropic-search work BIO10 and chromatin-density work BIO11 add mechanisms beyond pooled displacement mixtures.',
{'author_code':'https://github.com/elifesciences-publications/spot-on-matlab'})
add('BIO10','Guided nuclear exploration increases CTCF target search efficiency',
'https://www.nature.com/articles/s41589-019-0422-3','10.1038/s41589-019-0422-3',
['turn847140899search6','turn847140899search8'],'Author manuscript abstract/results excerpt and lab methods description',
'CTCF shows backward-biased, scale-dependent diffusion; experiments and an anisotropic transient-trapping model connect search behavior to clusters and an internal RNA-binding region.',
'Ordered displacements and perturbations can discriminate mechanisms that marginal displacement distributions cannot. This gives a concrete deeper path for the earlier CTCF work.',
'Short-step localization noise also creates anticorrelation; biological interpretation needs appropriate observation controls. No new raw-trajectory fit was performed here.',
{'type':'followup_to','id':'BIO09'},'Online December2019, issue2020; distinct from the2018 Spot-On paper.',
{'code':'https://gitlab.com/anders.sejr.hansen/anisotropy'})
add('BIO11','Chromatin organization drives the search mechanism of nuclear factors',
'https://www.nature.com/articles/s41467-023-42133-5','10.1038/s41467-023-42133-5',
['turn847140899search7'],'Primary indexed methods/results excerpt',
'Combined tracking and chromatin imaging relate nuclear-factor diffusion anisotropy and transient trapping to local chromatin density.',
'Environment geometry is a measurable explanatory variable, motivating models that condition prediction on local context.',
'A density-associated trapping mechanism is not a general proof of observer-created closure or a transferable numerical14.',
{'type':'followup_to','id':'BIO10'})
add('BIO12','Reactome data model and LDH reaction records',
'https://reactome.org/documentation/data-model',None,
['turn162630453search3','turn162630453search0','turn162630453search1'],'Official data-model semantics and both source reaction records',
'Reactome distinguishes location-qualified entities, catalysts, regulators, modified forms, complexes and reaction inputs/outputs. LDH records separately encode reversible chemistry and negative regulation.',
'Functional isomorphism must preserve these typed roles. Compartment names are not merely cosmetic, and active catalyst roles are not identical to measured protein counts.',
'A curated pathway graph does not supply kinetic rates, an exhaustive cell model or a unique shell assignment.',
{'type':'existing_contract','path':'inputs/source_token_contract.json','events':['R-HSA-71849','R-HSA-70510']},
'Latest recovered ControllerGate Chat9 records R0-R3 progress, R4/R5 unestablished and R6 notrun. This is later development, not a claim the whole effort stayed conceptual.')
add('BIO13','Proteomic analysis of ubiquitination substrates reveals a CTLH E3 ligase complex-dependent regulation of glycolysis',
'https://pubmed.ncbi.nlm.nih.gov/34383978/','10.1096/fj.202100664R',
['turn250687034search0','turn250687034search1','turn250687034search2'],'Primary abstract and key results; official Reactome regulatory event crosscheck',
'RanBPM/CTLH perturbation reduced LDHA/PKM2 ubiquitination; protein amounts stayed unchanged while enzyme activity and glycolysis increased in the reported conditions.',
'This directly grounds a missing distinction: material/protein abundance is insufficient to specify reaction activity. Our changing-context test formalizes the predictive consequence.',
'The new binary-switching model is illustrative, not fitted to this experiment. Reactome explicitly leaves the E2 enzyme and ubiquitin linkage type unresolved.',
{'type':'source_citation_from_existing_contract_reaction','reactome_event':'R-HSA-9861563'})
add('BIO14','Topological turbulence in the membrane of a living cell',
'https://bpb-us-e1.wpmucdn.com/sites.mit.edu/dist/9/2055/files/2020/08/s41567-020-0841-9.pdf','10.1038/s41567-020-0841-9',
['turn123767595view0'],'Full author PDF: experimental context, phase construction, winding and defect statistics',
'Rho-GTP waves in starfish oocyte membranes produce phase defects and pair dynamics captured by point-vortex and complex Ginzburg-Landau models;11 videos from7 oocytes were analyzed.',
'Strong mathematical correspondence means matched observables, equations and statistics across substrates. Retain signed phase, defect creation/annihilation and boundary terms.',
'The physical membrane is an active2D biochemical medium. Quantum-like vortex statistics do not establish quantum causation, cosmological topology orN14.',
'BN04')
add('BIO15','Life sets off a cascade of machines',
'https://pubmed.ncbi.nlm.nih.gov/39854238/','10.1073/pnas.2418000122',
['turn113210265search2','turn113210265search7'],'Primary abstract and introductory scope statements',
'A proposed descriptive language joins micro- and macro-cascades of biological machines around microbial space/time scales.',
'Helps organize nested functional dependencies and alternative multiscale explanations.',
'The authors explicitly frame a simplified conceptual account; it is not independent empirical proof of a TORUS ladder.',
'BN06')
add('BIO16','Universal Hyperuniform Organization in Looped Leaf Vein Networks',
'https://arxiv.org/abs/2311.09551','10.1103/PhysRevLett.133.028401',
['turn860727671search0','turn860727671academia25'],'Primary author abstract/version history and publisher abstract',
'Leaf-loop centers show suppressed long-wavelength density fluctuations, with a reported power law near0.64 and a modeled transport advantage.',
'Hidden order should be identified by a prespecified statistic and functional transport comparison against matched disordered networks.',
'Hyperuniformity is a long-wavelength statistical property, not visual recurrence alone or a proof of14/noise-floorN6.',
{'type':'root_recovered_prior_chat_lead','topic':'leaf-vein hyperuniformity'},'arXivv2June2024; PRL2024 identity matched.')
add('AI01','Recursive Language Models',
'https://arxiv.org/html/2512.24601v3','10.48550/arXiv.2512.24601',
['turn955120342view0','turn120932305view2'],'Primary v3: algorithms, main table, depth definitions, negative results, limitations',
'Programmatic external-context access and recursive calls improve several long-context tasks. v3 tests depths0-3 and trains an8B model; added depth helps some tasks but worsens others.',
'Persistent symbolic state, subroutine composition and explicit execution feedback are executable architectural mechanisms for TORUS-inspired controllers.',
'No14 optimum, biological isomorphism or general guarantee. Native coding skill, stopping behavior and high-variance costs matter. No LLM inference benchmark was run here.',
{'type':'outside_studies_docx','text_path':'deep_reassessment/trust_lane/24-Outside-Studies-with-TORUS-Ladder-Dynamics-Development-Angles.txt','lines':[1473,1677]},
'v3May11,2026 strengthens the older abstract-level audit with depth ablations and training; it is not only a summary hierarchy.',
{'code':'https://github.com/alexzhang13/rlm'})
add('AI02','Fractal basin geometry and the limits to predictability and reproducibility in deep learning',
'https://www.nature.com/articles/s42256-026-01336-3','10.1038/s42256-026-01336-3',
['turn763747775search0','turn123767595view1','turn564620621search2'],'User-provided full Nature MHT parsed; main methods, functional criterion, control scope and data statements read; latest arXiv history checked',
'A minimal model establishes a route to riddling; tested deep networks exhibit near-zero parameter/function uncertainty exponents. Functional exponents diagnose sensitivity, not basin geometry by themselves.',
'Separate exact replay from perturbation robustness, and parameter equality from functional equivalence. Require both near-zero exponent and substantial prediction differences.',
'Finite tested architectures and precision range do not establish an absolute failure of reproducibility everywhere. Main simplified settings have noiseless/full-batch and other supplementary controls.',
{'type':'user_uploaded_MHT','source_sha256':'ebba09f9f83ce49876df5dfa9a84fd22be414f4de918bf602ceb1a4ffc4b7187','local_extraction':'inputs/fractal_article_text.txt'},
'PublishedNov5,2026; arXiv2510.05606v3 revisedNov20,2026. No training experiment reproduced in this lane.',
{'code':'https://doi.org/10.5281/zenodo.23103493','data_and_code':'https://doi.org/10.24433/CO.8310374.v1'})
add('METHOD01','Syntactic Markovian Bisimulation for Chemical Reaction Networks',
'https://arxiv.org/abs/1707.02132','10.48550/arXiv.1707.02132',
['turn474310242academia6'],'Primary author abstract and scope',
'Species equivalence can induce stochastic state-space lumping without building the whole original chain.',
'Moves functional correspondence from names or graph shape to a relation preserving transition probabilities.',
'Our finite state-partition audit is not an implementation of this syntactic species algorithm or a new general theorem.',
later='METHOD02 supplies a later stronger maximal species-equivalence method for arbitrary-order reactions.')
add('METHOD02','Exact maximal reduction of stochastic reaction networks by species lumping',
'https://academic.oup.com/bioinformatics/article/37/15/2175/6126804','10.1093/bioinformatics/btab081',
['turn474310242search1'],'Primary indexed abstract and comparison with2017 method',
'A maximal species-lumping method preserves stochastic mass-action dynamics; it extends earlier sufficient-only, at-most-bimolecular results.',
'Use established stochastic equivalence as a comparator and preserve kinetic parameters or prove parameter independence.',
'State projection, species aggregation and deterministic ODE reduction are different constructions. Our audit certifies only its explicitly enumerated observers.',
{'type':'followup_to','id':'METHOD01'},data={'software':'https://www.erode.eu'})
add('GCP01','Effects of mass consciousness: changes in random data during global events',
'https://pubmed.ncbi.nlm.nih.gov/22051562/','10.1016/j.explore.2011.08.003',
['turn564620621search4'],'Primary indexed abstract only',
'Authors report aggregate deviations over345 designated event tests in a network of random generators.',
'Useful stress-test of event selection, conditioning, multiple analysis choices and separation of anomaly from proposed mechanism.',
'No raw-data audit or independent replication here. Statistical rejection of one null does not identify consciousness, TORUS, or observer backaction.',
{'type':'root_recovered_prior_chat_lead'},'Later same-project analysis GCP02 explicitly does not support the global-consciousness interpretation.')
add('GCP02','Searching for Global Consciousness: A17-Year Exploration',
'https://pubmed.ncbi.nlm.nih.gov/28279629/','10.1016/j.explore.2016.12.003',
['turn860727671view2'],'Primary indexed abstract and publication details',
'The later analysis reports a cumulative statistical anomaly but concludes its data do not support the global-consciousness proposal.',
'Retain later adverse interpretation when reviewing an earlier favorable aggregate statistic.',
'Its alternative anomalous-experimenter interpretation is also not established by this audit. Neither version validates TORUS.',
{'type':'followup_to','id':'GCP01'})
add('EXTRA01','Adeno-associated viruses for efficient gene expression in the axolotl nervous system',
'https://pubmed.ncbi.nlm.nih.gov/40042904/','10.1073/pnas.2421373122',
['turn292560342search0','turn292560342search5'],'Primary indexed abstract/title and exact association from institutional press account',
'A viral gene-delivery and projection-mapping toolset broadens access to axolotl neuronal circuits.',
'Potential future measurement/perturbation platform for circuit recovery, not an existing ControllerGate test.',
'Does not itself demonstrate a theory of recursive regeneration or prove functional closure.',
{'type':'archive_url','source_file':'project_sources/11-TORUS-Chat-Archive-2-Recursive-Expansion-Intelligence-Structuring.txt','line':13516})
add('EXTRA02','High-Spin Manganese(V) in an Active Center Analogue of the Oxygen-Evolving Complex',
'https://pubmed.ncbi.nlm.nih.gov/39969233/','10.1021/jacs.4c14543',
['turn292560342search1'],'Primary indexed abstract and experimental-method identity',
'X-ray spectroscopy and multireference calculations identify high-spin Mn(V) in a simplified dimanganese cluster and reject a competing Mn(IV)-oxyl description.',
'A good example of distinguishing competing internal-state models using multiple observables rather than naming analogies.',
'An active-center analogue is not an intact photosynthetic system, and oxidation states are not TLD dimensions.',
{'type':'archive_url','source_file':'project_sources/11-TORUS-Chat-Archive-2-Recursive-Expansion-Intelligence-Structuring.txt','line':3618})
add('EXTRA03','Visualizing nanoparticle surface dynamics and instabilities enabled by deep denoising',
'https://pubmed.ncbi.nlm.nih.gov/40014729/','10.1126/science.ads2688',
['turn292560342search2','turn292560342search6'],'Primary indexed metadata and author-institution publication abstract',
'Unsupervised image denoising permits millisecond-scale analysis of fluxional platinum nanoparticle surfaces in a specified gas/environment setting.',
'A measurable noise-floor/structure question needs signal-preserving reconstruction checks and ground-truth or held-out imaging controls.',
'Denoising revealing structure does not selectN6 or prove that an observer generated the structure.',
{'type':'archive_url','source_file':'project_sources/11-TORUS-Chat-Archive-2-Recursive-Expansion-Intelligence-Structuring.txt','line':13875})
add('EXTRA04','Time-resolved Brownian tomography of single nanocrystals in liquid during oxidative etching',
'https://www.nature.com/articles/s41467-025-56476-8','10.1038/s41467-025-56476-8',
['turn292560342search3'],'Primary indexed abstract and introduction',
'Time-resolved3D atomic maps track individual Pt nanocrystals becoming disordered during oxidative etching at small size.',
'Retain per-object trajectories and chemical/environment conditions instead of only an ensemble order label.',
'This is a native size/surface/chemistry mechanism, not evidence for a universal discrete dimension threshold.',
{'type':'archive_url','source_file':'project_sources/11-TORUS-Chat-Archive-2-Recursive-Expansion-Intelligence-Structuring.txt','line':13888},
'The recovered November catalogue QM24 already corrected the original broader interpretation; this is a recheck, not a newly discovered old error.')

ledger={'schema':'bio_ai_external_study_audit.v1','created_utc':datetime.now(timezone.utc).isoformat(),
'coverage':'Selected biology/neuroscience/AI studies and relevant method comparators, crosschecked against the recovered catalogue and available texts. Not an exhaustive review of all external studies or a replication of their data.',
'entry_count':len(entries),'entries':entries,
'general_rules':['Historical source corrections are preserved and credited.','Primary abstracts are not mislabeled as full-paper audits.','No paper alone validates TORUS; constructive connections are explicitly inferences.','No comprehensive claim of absence of retractions is made.','Full user-uploaded article text is local input only, not included in the public-safe package.']}
(P/'STUDY_LEDGER.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False)+'\n')
print('Saved',len(entries),'entries')

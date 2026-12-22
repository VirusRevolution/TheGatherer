<script>
	import BatchDisplay           from './BatchDisplay.svelte';
	import ElectronMicroscopy     from './electronmicroscopy/ElectronMicroscopy.svelte';
	import EmDisplay              from './electronmicroscopy/Display.svelte';
	import Experiments            from './Experiments.svelte';
	import ExperimentDisplay      from './ExperimentDisplay.svelte';
	import InfectionExperiments   from './infection/Experiments.svelte';
	import InfectionSampleDisplay from './infection/SampleDisplay.svelte';
	import NanoparticleTracking   from './nanoparticles/Tracking.svelte';
	import NptDisplay             from './nanoparticles/TrackingDisplay.svelte';
	import Sequences              from './sequencing/Sequences.svelte';
	import SequencingDisplay      from './sequencing/Display.svelte';
	import UserDisplay            from './UserDisplay.svelte';

	let { experiment } = $props();
	let selected       = $state(null);

    let detail = $state({
        type : null,
        data : null
    });

    function displayEM(em){
        detail.type = 'em';
        detail.data = em;
    }

    function displayNPT(npt){
        detail.type = 'npt';
        detail.data = npt;
    }

    function displaySample(sample){
        detail.type = 'sample';
        detail.data = sample;
    }

    function displaySequencing(sequencing){
        detail.type = 'seq';
        detail.data = sequencing;
    }

    function resetOnExperimentChange(){
		if (experiment) detail.type = null;
    }

	$effect(resetOnExperimentChange);
</script>

<section class="experiment">
    <h1>Experiment {experiment.id}</h1>

    <table>
        <tbody>
            <tr>
                <th>ID</th>
                <td>{experiment.id}</td>
            </tr>
            <tr>
                <th>Batch</th>
                <td>{experiment.batch}</td>
            </tr>
            <tr>
                <th>Aliquot</th>
                <td>{experiment.aliquots}</td>
            </tr>
            <tr>
                <th>Title</th>
                <td>{experiment.title}</td>
            </tr>
            <tr>
                <th>Responsible person</th>
                <td>
                    <UserDisplay id={experiment.responsible_person} />
                </td>
            </tr>
            <tr>
                <th>Date</th>
                <td>{experiment.date.replace('T', ' ')}</td>
            </tr>
        </tbody>
    </table>
    <p>{experiment.description}</p>

    <Sequences            {experiment} {displaySequencing} bind:selected />
    <InfectionExperiments {experiment} {displaySample}     bind:selected />
    <NanoparticleTracking {experiment} {displayNPT}        bind:selected />
    <ElectronMicroscopy   {experiment} {displayEM}         bind:selected />
</section>

{#if detail.type == 'em'}
<EmDisplay em={detail.data} />
{/if}

{#if detail.type == 'seq'}
<SequencingDisplay sequencing={detail.data} />
{/if}

{#if detail.type == 'sample'}
<InfectionSampleDisplay sample={detail.data} />
{/if}

{#if detail.type == 'npt'}
<NptDisplay npt={detail.data} />
{/if}
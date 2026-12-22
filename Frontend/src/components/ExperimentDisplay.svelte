<script>
	import BatchDisplay      from './BatchDisplay.svelte';
	import Experiments       from './Experiments.svelte';
	import ExperimentDisplay from './ExperimentDisplay.svelte';
	import InfectionExperiments from './InfectionExperiments.svelte';
	import InfectionSampleDisplay from './InfectionSampleDisplay.svelte';
	import RamanSpectroscopy from './RamanSpectroscopy.svelte';
	import RamanSpectroscopyDisplay from './RamanSpectroscopyDisplay.svelte';
	import Sequences         from './Sequences.svelte';
	import SequencingDisplay from './SequencingDisplay.svelte';
	import UserDisplay       from './UserDisplay.svelte';

	let { experiment } = $props();
	let selected = $state(null);

    let detail = $state({
        type : null,
        data : null
    });

    function displaySample(sample){
        detail.type = 'sample';
        detail.data = sample;
    }

    function displaySequencing(sequencing){
        detail.type = 'seq';
        detail.data = sequencing;
    }

    function displayRamanSpectroscopy(ramanSpectroscopy){
        detail.type = 'ramanSpectroscopy';
        detail.data = ramanSpectroscopy;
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

    <Sequences {experiment} {displaySequencing} {selected} />
    <RamanSpectroscopy {experiment} {displayRamanSpectroscopy} {selected} />
    <InfectionExperiments {experiment} {displaySample} bind:selected />
</section>

{#if detail.type == 'seq'}
<SequencingDisplay sequencing={detail.data} />
{/if}

{#if detail.type == 'ramanSpectroscopy'}
<RamanSpectroscopyDisplay ramanSpectroscopy={detail.data} />
{/if}

{#if detail.type == 'sample'}
<InfectionSampleDisplay sample={detail.data} />
{/if}
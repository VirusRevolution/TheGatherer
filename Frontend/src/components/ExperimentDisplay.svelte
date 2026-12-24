<script>
	import { user } from '../lib/user.svelte';
	import InfectionExperiments   from './infection/Experiments.svelte';
	import InfectionSampleDisplay from './infection/SampleDisplay.svelte';
	import NanoparticleTracking   from './nanoparticles/Tracking.svelte';
	import NptDisplay             from './nanoparticles/TrackingDisplay.svelte';
	import Sequences              from './sequencing/Sequences.svelte';
	import SequencingDisplay      from './sequencing/Display.svelte';
	import UserDisplay            from './UserDisplay.svelte';

	let { experiment, onEdit } = $props();
	let canEdit = $derived(user.is_admin || experiment.responsible_person === user.id);
	let selected       = $state(null);

    let detail = $state({
        type : null,
        data : null
    });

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
    <h1>Technique {experiment.id}</h1>
    {#if user.is_admin}<button onclick={onEdit}>Edit Technique</button>{/if}

    <table>
        <tbody>
            <tr>
                <th>ID</th>
                <td>{experiment.id}</td>
            </tr>
            <tr>
                <th>Experiment</th>
                <td>{experiment.batch}</td>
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

    <Sequences            {experiment} {canEdit} {displaySequencing} bind:selected />
    <InfectionExperiments {experiment} {canEdit} {displaySample}     bind:selected />
    <NanoparticleTracking {experiment} {canEdit} {displayNPT}        bind:selected />
</section>

{#if detail.type == 'seq'}
<SequencingDisplay sequencing={detail.data} {canEdit} />
{/if}

{#if detail.type == 'sample'}
<InfectionSampleDisplay sample={detail.data} />
{/if}

{#if detail.type == 'npt'}
<NptDisplay npt={detail.data} {canEdit} />
{/if}
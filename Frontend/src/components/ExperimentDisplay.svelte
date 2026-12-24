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
	let selected = $state(null);
	let showDetails = $state(false);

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

</script>

<section class="technique-detail">
    <h1>Technique: {experiment.id}</h1>
    <div class="detail-actions">
        <button aria-expanded={showDetails} onclick={() => showDetails = !showDetails}>
            {showDetails ? 'Hide' : 'Show'} technique details
        </button>
        {#if user.is_admin}<button onclick={onEdit}>Edit technique details</button>{/if}
    </div>

    {#if showDetails}
        <table class="details-table">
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
                <tr>
                    <th>Description</th>
                    <td>{experiment.description}</td>
                </tr>
            </tbody>
        </table>
    {/if}

    <table class="data-table" aria-label="Technique data">
        <tbody>
            <Sequences            {experiment} {canEdit} {displaySequencing} bind:selected />
            <InfectionExperiments {experiment} {canEdit} {displaySample}     bind:selected />
            <NanoparticleTracking {experiment} {canEdit} {displayNPT}        bind:selected />
        </tbody>
    </table>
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

<style>
    .technique-detail {
        display: block;
        text-align: left;
    }
    .detail-actions {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: .5rem;
        margin-bottom: 1.5rem;
    }
    .details-table {
        border-collapse: collapse;
        margin: 1rem auto;
    }
    .details-table th, .details-table td {
        border: 1px solid #999;
        padding: .5rem 1rem;
    }
    .data-table {
        width: 100%;
        border-collapse: collapse;
    }
    .data-table :global(th), .data-table :global(td) {
        border: 1px solid #999;
        padding: .5rem;
        text-align: left;
        vertical-align: top;
    }
    .data-table :global(.row-records > button) {
        display: block;
    }
    .data-table :global(.row-records > button + button) {
        margin-top: .5rem;
    }
</style>

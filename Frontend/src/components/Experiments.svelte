<script>
    import Overlay from './Overlay.svelte';
    import Sequences    from './Sequences.svelte';
    import SequenceForm from './SequencingForm.svelte';
    let { aliquot } = $props();
    let form = $state(null);

    function addSeq() {
        form = 'sequence'
    }

    function addInf() {
        form = 'infection';
    }

    function closeOverlay() {
        form = null;
    }
</script>
<h2>Experiments</h2>
<button onclick={addSeq}>Add Sequence Data</button>
<button onclick={addInf}>Add Infection Experiment</button>

<Sequences {aliquot} />

{#if form === 'sequence'}
<Overlay onclose={closeOverlay}>
    <SequenceForm />
</Overlay>
{/if}
{#if form === 'infection'}
<Overlay onclose={closeOverlay}>
Infection Form not implemented
</Overlay>
{/if}
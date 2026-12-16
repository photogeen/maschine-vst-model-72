// Offline VST3 host. Runs without opening audio devices or the Maschine project.
use std::{
    ffi::{c_char, c_void, CStr, CString},
    mem::zeroed,
    ptr::null_mut,
};
use vst3::{Class, ComPtr, ComWrapper, Interface, Steinberg::Vst::*, Steinberg::*};
extern "C" {
    fn dlopen(path: *const c_char, flags: i32) -> *mut c_void;
    fn dlsym(handle: *mut c_void, name: *const c_char) -> *mut c_void;
    fn dlerror() -> *const c_char;
}
struct Notes;
impl Class for Notes {
    type Interfaces = (IEventList,);
}
impl IEventListTrait for Notes {
    unsafe fn getEventCount(&self) -> i32 {
        2
    }
    unsafe fn getEvent(&self, i: i32, e: *mut Event) -> tresult {
        *e = zeroed();
        (*e).r#type = i as u16;
        if i == 0 {
            (*e).sampleOffset = 32;
            (*e).__field0.noteOn.pitch = 48;
            (*e).__field0.noteOn.velocity = 0.8;
        } else {
            (*e).sampleOffset = 3000;
            (*e).__field0.noteOff.pitch = 48;
        }
        kResultOk
    }
    unsafe fn addEvent(&self, _: *mut Event) -> tresult {
        kNotImplemented
    }
}
fn main() {
    unsafe {
        let file = CString::new(std::env::args().nth(1).unwrap()).unwrap();
        let h = dlopen(file.as_ptr(), 2);
        if h.is_null() {
            panic!("{:?}", CStr::from_ptr(dlerror()))
        }
        let get: extern "system" fn() -> *mut IPluginFactory =
            std::mem::transmute(dlsym(h, c"GetPluginFactory".as_ptr()));
        let f = ComPtr::from_raw(get()).unwrap();
        let f2 = f.cast::<IPluginFactory2>().unwrap();
        let mut info: PClassInfo2 = zeroed();
        assert_eq!(f2.getClassInfo2(0, &mut info), 0);
        println!(
            "{:?} {:?}",
            CStr::from_ptr(info.name.as_ptr()),
            CStr::from_ptr(info.subCategories.as_ptr())
        );
        let mut factory_info: PFactoryInfo = zeroed();
        assert_eq!(f.getFactoryInfo(&mut factory_info), 0);
        assert_eq!(CStr::from_ptr(factory_info.vendor.as_ptr()), c"CreativeCave");
        assert_eq!(CStr::from_ptr(info.vendor.as_ptr()), c"CreativeCave");
        println!("Vendor CreativeCave (factory and class)");
        let mut raw = null_mut();
        assert_eq!(
            f.createInstance(
                info.cid.as_ptr().cast(),
                IComponent::IID.as_ptr().cast(),
                &mut raw
            ),
            0
        );
        let comp = ComPtr::from_raw(raw as *mut IComponent).unwrap();
        assert_eq!(comp.initialize(null_mut()), 0);
        let mut cid = zeroed();
        assert_eq!(comp.getControllerClassId(&mut cid), 0);
        assert_eq!(
            f.createInstance(
                cid.as_ptr().cast(),
                IEditController::IID.as_ptr().cast(),
                &mut raw
            ),
            0
        );
        let ctrl = ComPtr::from_raw(raw as *mut IEditController).unwrap();
        ctrl.initialize(null_mut());
        assert_eq!(ctrl.getParameterCount(), 62);
        for i in 0..62 {
            let mut p = zeroed();
            assert_eq!(ctrl.getParameterInfo(i, &mut p), 0);
            assert_eq!(p.id, i as u32);
            assert!((0.0..=1.0).contains(&p.defaultNormalizedValue));
        }
        assert_eq!(comp.getBusCount(1, 0), 1);
        assert_eq!(comp.getBusCount(0, 1), 1);
        let audio = comp.cast::<IAudioProcessor>().unwrap();
        let notes = ComWrapper::new(Notes).to_com_ptr::<IEventList>().unwrap();
        for rate in [44100., 48000., 88200., 96000.] {
            let mut setup: ProcessSetup = zeroed();
            setup.sampleRate = rate;
            setup.maxSamplesPerBlock = 4096;
            assert_eq!(audio.setupProcessing(&mut setup), 0);
            comp.setActive(1);
            audio.setProcessing(1);
            let mut l = [0f32; 4096];
            let mut r = l;
            let mut ptrs = [l.as_mut_ptr(), r.as_mut_ptr()];
            let mut out: AudioBusBuffers = zeroed();
            out.numChannels = 2;
            out.__field0.channelBuffers32 = ptrs.as_mut_ptr();
            let mut d: ProcessData = zeroed();
            d.numOutputs = 1;
            d.numSamples = 4096;
            d.outputs = &mut out;
            d.inputEvents = notes.as_ptr();
            assert_eq!(audio.process(&mut d), 0);
            for ch in [l, r] {
                assert!(ch.iter().all(|x| x.is_finite()));
                assert!(ch.iter().any(|x| x.abs() > 0.001));
            }
            println!(
                "{} Hz peak {:.4}",
                rate,
                l.iter().copied().fold(0., f32::max)
            );
            audio.setProcessing(0);
            comp.setActive(0);
        }
        ctrl.terminate();
        comp.terminate();
    }
}

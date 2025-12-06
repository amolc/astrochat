
$(".click-to-play").click(function () {
    clickToPlay += 1;
    // $(".ivybears-header").addClass("d-none");
    $(".hold-to-speak.outside").removeClass("op-0-1");
    $(".hold-to-speak.outside").addClass("startVoice");
    $(".ai-chat .menu-container").removeClass("menu-done");
    $(".chatbot_inner_2").addClass("d-none");
    $(".mic-guide").addClass("d-none");
    $(".suggestions-slider").removeClass("d-none");
    $(".chatbot__box").addClass("op-0");
    $(".ai-chat.back-button").addClass("d-none");

    $(".ai-chat").removeClass("op-1");
    $(".ai-chat").addClass("op-0");
    $(".ar-into-animation").removeClass("d-none");

    setTimeout(doAfterLoad, 500);
    function doAfterLoad() {
        $(".ai-chat").addClass("d-none");
        $(".ar-into-animation").removeClass("op-0");
        $(".ar-into-animation").addClass("op-1");

        $('.suggestions-slider').slick('unslick');
    }
    $(".chatbot__chat.incoming").removeClass("listen-text");
    $(".sound-toggle.off").removeClass("d-none");
    $(".sound-toggle.on").addClass("d-none");
    stopAllSpeech();
    stopAnimation();
    // stopAnimateSpeaking();
    stopIdleAnimation();
    aiMusic2.currentTime = 0;
    aiMusic2.play();


    

    // if first clicked
    if (clickToPlay <= 1) {
        popWhole.currentTime = 0;
        popWhole.play();
        setTimeout(doAfterLoad500, 500);
        function doAfterLoad500() {
            $(".png-sequence-ar").removeClass("d-none");
            playArIntroAnimation();
        }

        timeOutPop = setTimeout(delayPop, 5000);
        function delayPop() {
            $(".gadget-container .gadget-item:nth-child(1)").removeClass("op-0-1-none");
            $(".gadget-container .gadget-item:nth-child(1)").addClass("pop-item");

            timeOutPop1 = setTimeout(delayPop1, 150);
            function delayPop1() {
                $(".gadget-container .gadget-item:nth-child(2)").removeClass("op-0-1-none");
                $(".gadget-container .gadget-item:nth-child(2)").addClass("pop-item");

                timeOutPop1 = setTimeout(delayPop1, 150);
                function delayPop1() {
                    $(".gadget-container .gadget-item:nth-child(3)").removeClass("op-0-1-none");
                    $(".gadget-container .gadget-item:nth-child(3)").addClass("pop-item");

                    timeOutPop1 = setTimeout(delayPop1, 150);
                    function delayPop1() {
                        $(".gadget-container .gadget-item:nth-child(4)").removeClass("op-0-1-none");
                        $(".gadget-container .gadget-item:nth-child(4)").addClass("pop-item");

                        timeOutPop1 = setTimeout(delayPop1, 150);
                        function delayPop1() {
                            $(".menu-items .ask-me-anyting").removeClass("op-0-1-none");
                            $(".menu-items .ask-me-anyting").addClass("pop-item");

                        }
                    }

                }
            }
        }
    }

    else {
        playArIdleAnimation();
    }
});
